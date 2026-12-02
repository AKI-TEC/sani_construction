# Sani Construction Document Portal

This is a standalone secure PDF portal for the Sani Construction document shared by QR code.

It is intentionally separate from the main Flask construction-management application.

## Required environment variables

- `SECRET_KEY`: random session secret
- `SECURITY_CODE`: code required to open the document

## Local run

```powershell
cd document-portal
python -m pip install -r requirements.txt
$env:SECRET_KEY="replace-with-a-random-secret"
$env:SECURITY_CODE="replace-with-a-private-code"
python app.py
```

Open `http://127.0.0.1:5000`.

## Railway deployment

Deploy this `document-portal` directory as a separate Railway service. Configure `SECRET_KEY` and `SECURITY_CODE`, then use:

```text
gunicorn --bind 0.0.0.0:$PORT --workers 2 --timeout 120 app:app
```
