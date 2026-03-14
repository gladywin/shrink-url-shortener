from flask import Flask, render_template, request, redirect
from pymongo import MongoClient
import random
import string
import datetime
import qrcode
import os
from dotenv import load_dotenv
import pytz
from urllib.parse import urlparse

load_dotenv()

app = Flask(__name__)

# DATABASE CONNECTION
mongo_uri = os.getenv("MONGO_URI")
client = MongoClient(mongo_uri)
db = client["url_shortener"]
collection = db["urls"]

# Generate random short code
def generate_code(length=6):
    characters = string.ascii_letters + string.digits
    return ''.join(random.choice(characters) for _ in range(length))

# URL validation
def is_valid_url(url):
    try:
        result = urlparse(url)
        return all([result.scheme in ("http", "https"), result.netloc])
    except:
        return False

# Set local timezone
LOCAL_TZ = pytz.timezone("Asia/Manila")

@app.route("/", methods=["GET", "POST"])
def index():
    short_url = None
    qr_path = None
    expire_date = None
    stats_url = None
    error = None

    if request.method == "POST":
        long_url = request.form["long_url"]

        # Validate URL
        if not is_valid_url(long_url):
            error = "Invalid URL. Make sure it starts with http:// or https://"
            return render_template("main_page.html", error=error)

        code = generate_code()
        created = datetime.datetime.utcnow().replace(tzinfo=pytz.UTC)

        # Start datetime
        start_str = request.form.get("start_datetime")
        if start_str:
            local_dt = datetime.datetime.strptime(start_str, "%Y-%m-%dT%H:%M")
            local_dt = LOCAL_TZ.localize(local_dt)
            start = local_dt.astimezone(pytz.UTC)
        else:
            start = created

        # End datetime / expiration
        expire_str = request.form.get("expire_datetime")
        if expire_str:
            local_dt = datetime.datetime.strptime(expire_str, "%Y-%m-%dT%H:%M")
            local_dt = LOCAL_TZ.localize(local_dt)
            expire = local_dt.astimezone(pytz.UTC)
        else:
            expire = start + datetime.timedelta(days=7)

        # Password validation
        password = request.form.get("password") or ""
        if password and len(password) < 5:
            error = "Password must be at least 5 characters"
            return render_template("main_page.html", error=error)

        # Save to database
        collection.insert_one({
            "code": code,
            "long_url": long_url,
            "clicks": 0,
            "created_at": created,
            "start_at": start,
            "expire_at": expire,
            "password": password
        })

        short_url = request.host_url + code
        stats_url = request.host_url + "stats/" + code
        expire_date = expire.astimezone(LOCAL_TZ).strftime("%Y-%m-%d %H:%M")

        # Generate QR code
        os.makedirs("static/qr_codes", exist_ok=True)
        qr_file = f"static/qr_codes/{code}.png"
        qr = qrcode.make(short_url)
        qr.save(qr_file)
        qr_path = "/static/qr_codes/" + code + ".png"

    return render_template(
        "main_page.html",
        short_url=short_url,
        qr_path=qr_path,
        expire_date=expire_date,
        stats_url=stats_url,
        error=error
    )

@app.route("/<code>", methods=["GET", "POST"])
def redirect_url(code):
    data = collection.find_one({"code": code})
    if not data:
        return "URL not found"

    now = datetime.datetime.utcnow().replace(tzinfo=pytz.UTC)

    # Ensure datetimes are aware
    start_at = data["start_at"]
    if start_at.tzinfo is None:
        start_at = start_at.replace(tzinfo=pytz.UTC)
    expire_at = data["expire_at"]
    if expire_at.tzinfo is None:
        expire_at = expire_at.replace(tzinfo=pytz.UTC)

    # Check start
    if now < start_at:
        start_local = start_at.astimezone(LOCAL_TZ)
        return f"This link is not active yet. Starts at {start_local.strftime('%Y-%m-%d %H:%M')}"

    # Check expiration
    if now > expire_at:
        return "This link has expired."

    # Check password
    if data.get("password"):
        if request.method == "POST":
            entered = request.form.get("password")
            if entered != data["password"]:
                return render_template("password_prompt.html", code=code, error="Incorrect password")
        else:
            return render_template("password_prompt.html", code=code, error=None)

    # Increment clicks
    collection.update_one({"code": code}, {"$inc": {"clicks": 1}})
    return redirect(data["long_url"])

@app.route("/stats/<code>")
def stats(code):
    data = collection.find_one({"code": code})
    if not data:
        return "Link not found"

    short_url = request.host_url + code
    qr_path = "/static/qr_codes/" + code + ".png"
    expire_local = data["expire_at"]
    if expire_local.tzinfo is None:
        expire_local = expire_local.replace(tzinfo=pytz.UTC)
    expire_local = expire_local.astimezone(LOCAL_TZ).strftime("%Y-%m-%d %H:%M")

    return render_template(
        "analytics.html",
        long_url=data["long_url"],
        short_url=short_url,
        clicks=data["clicks"],
        expire=expire_local,
        qr_path=qr_path
    )

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)