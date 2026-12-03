# SmartVision FireGuard

Flask web app for video-based fire monitoring using a YOLO model (Ultralytics).

## Run locally

```bash
cd SmartVision-FireGuard-main
pip install -r requirements.txt
python app.py
```

Then open http://localhost:5000

## Environment variables

| Variable | Purpose |
|---|---|
| `SECRET_KEY` | Session signing key. Set it in production, or users are logged out on every restart. |
| `ADMIN_EMAIL`, `ADMIN_PASSWORD` | Admin account. None is created unless `ADMIN_PASSWORD` is set. |
| `MAIL_USERNAME`, `MAIL_PASSWORD` | Gmail account used to send OTP and alert emails. |
