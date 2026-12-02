import os
import secrets
from datetime import timedelta
from pathlib import Path

from flask import Flask, jsonify, request, send_file, send_from_directory, session

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "qr app" / "qr assets"
PDF_FILE = ASSETS / "NIT.pdf"
LOGO_FILE = ASSETS / "sc_logo.png"

app = Flask(__name__)
app.config.update(
    SECRET_KEY=os.environ.get("SECRET_KEY", secrets.token_hex(32)),
    PERMANENT_SESSION_LIFETIME=timedelta(hours=1),
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
)


@app.get("/")
def home():
    return send_from_directory(ROOT, "index.html")


@app.get("/styles.css")
def styles():
    return send_from_directory(ROOT, "styles.css", mimetype="text/css")


@app.get("/app.js")
def javascript():
    return send_from_directory(ROOT, "app.js", mimetype="application/javascript")


@app.get("/assets/sc_logo.png")
def logo():
    return send_file(LOGO_FILE, mimetype="image/png", max_age=3600)


@app.post("/api/access")
def verify_access():
    supplied_code = str((request.get_json(silent=True) or {}).get("code", ""))
    expected_code = os.environ.get("SECURITY_CODE", "Admin123")

    if not secrets.compare_digest(supplied_code, expected_code):
        return jsonify(error="Invalid code"), 401

    session.clear()
    session.permanent = True
    session["document_authorised"] = True
    return jsonify(ok=True)


@app.get("/api/document")
def document():
    if not session.get("document_authorised"):
        return "Authorisation required", 401

    download = request.args.get("download") == "1"
    response = send_file(
        PDF_FILE,
        mimetype="application/pdf",
        as_attachment=download,
        download_name="Sani-Construction-NIT.pdf" if download else None,
        max_age=0,
    )
    response.headers["Cache-Control"] = "private, no-store"
    return response


@app.post("/api/logout")
def logout():
    session.clear()
    return "", 204


if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=int(os.environ.get("PORT", 5000)),
        debug=os.environ.get("FLASK_DEBUG") == "1",
    )
