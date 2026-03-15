# shrink-url-shortener
SHRINK: Smart Short Link Generator 

SHRINK is a modern URL shortener that allows users to shorten, customize, and track links with additional features like password protection, link expiration, and optional QR code generation. Built with Flask and MongoDB, SHRINK is designed as a professional web app with a clean and interactive user interface.

🔹 Features:
    Shorten long URLs with a custom random code.
    Set start and expiration dates for each link.
    Optional password protection for links.
    Generate QR codes optionally for each short link.
    Track analytics: clicks, original URL, expiration date.
    Responsive UI with interactive toggles.
    URL validation ensures only proper URLs are accepted.
    MongoDB backend for storage.

💻 Technologies Used:
    Python 3.10+
    Flask – web framework
    MongoDB – database for storing URLs and analytics
    PyMongo – Python driver for MongoDB
    qrcode – generates QR codes for links
    pytz – timezone handling
    HTML / CSS / JavaScript – frontend
    dotenv – manage environment variables

🚀 Features in Action:
    Users can paste a long URL and click "Shorten" button.
    Optional Password, Expiration, and Generate QR toggles appear.
    Only generate a QR code if the user clicks the option.
    Clean analytics page shows clicks, short URL, expiration, and QR (if generated).
    Links not active yet or expired show a message.

📦 Project Structure:
    shrink/
    ├─ app.py              # Main Flask application
    ├─ templates/
    │   ├─ main_page.html
    │   ├─ analytics.html
    │   ├─ password_prompt.html
    │   └─ message.html
    ├─ static/
    │   ├─ design.css
    │   └─ qr_codes/       # Stores generated QR codes
    ├─ .env                # MongoDB URI (not uploaded to GitHub)
    └─ README.md           # Project documentation

⚙️ Installation & Setup
    Clone the repository
    Create a virtual environment
    Install dependencies
    Create a .env file in the project root with your MongoDB URI
    Run the application