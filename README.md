<div align="center">

# SmartVision FireGuard

**Video-based fire and smoke detection with a live monitoring dashboard.**

[![Live Demo](https://img.shields.io/badge/Live%20Demo-Render-46E3B7?logo=render&logoColor=white)](https://smartvision-fireguard-rqhf.onrender.com/)
![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-Web%20App-000000?logo=flask&logoColor=white)
![YOLO11](https://img.shields.io/badge/YOLO11n-Detection-111F68)
![ONNX Runtime](https://img.shields.io/badge/ONNX-Runtime-005CED?logo=onnx&logoColor=white)

### [Try the live demo](https://smartvision-fireguard-rqhf.onrender.com/)

</div>

> The demo may take about a minute to load if it has been idle. No login is needed to watch.

## Overview

SmartVision FireGuard watches video sources for **fire** and **smoke** using a YOLO11n model. Detections are checked over time before an alarm is raised, which helps filter out brief false positives.

## Screenshots

### Live monitoring
![Monitoring console with fire and smoke detected](docs/screenshots/monitoring.png)

### Admin view
![Video sources in view-only mode](docs/screenshots/admin-view.png)

### Admin sign-in
![Sign-in page](docs/screenshots/sign-in.png)

## Features

- Live video feed with fire and smoke bounding boxes
- Confidence scores, inference latency and detection logs
- Fire confirmed after 10 consecutive seconds of detection
- Switch between User and Admin views (visitors are view-only)
- Admins can add and delete video sources
- Email fire alerts, when mail is configured

## How it works

1. Frames are read from the video source.
2. The YOLO11n model, running on ONNX Runtime, detects fire and smoke.
3. About once a second, the result is added to a 30-second window.
4. Sustained fire raises an alarm with a risk score.

## Tech stack

Python, Flask, OpenCV, ONNX Runtime, SQLite, Tailwind CSS, Gunicorn, Docker.

## Run locally

```bash
git clone https://github.com/sisirats005-ux/SmartVision-Fireguard-.git
cd SmartVision-Fireguard-/SmartVision-FireGuard-main
pip install -r requirements.txt
python app.py
```

Open http://localhost:5000

## Environment variables

| Variable | Purpose |
|---|---|
| `SECRET_KEY` | Session signing key |
| `ADMIN_EMAIL`, `ADMIN_PASSWORD` | Admin account, created only if a password is set |
| `DEMO_USER_EMAIL`, `DEMO_USER_PASSWORD` | Optional demo user account |
| `MAIL_USERNAME`, `MAIL_PASSWORD` | Gmail account for alert and OTP emails |

## Deploy on Render

1. In Render, choose **New > Blueprint** and select this repository.
2. Enter the admin email and password when asked.

## Project structure

```text
├── SmartVision-FireGuard-main/
│   ├── app.py               # Flask routes, accounts, alerts
│   ├── video_processor.py   # Video streaming and temporal checks
│   ├── detector.py          # ONNX model inference
│   ├── models/              # Trained model
│   ├── templates/           # Web pages
│   └── static/              # Demo video
├── docs/screenshots/
├── Dockerfile
└── render.yaml
```

## Limitations

- The free hosted demo sleeps when idle and may play slowly.
- Accounts and uploaded videos are reset when the free instance restarts.
- Email does not work on Render's free plan.
- The model can miss fire or smoke, or raise false alarms. It is not a replacement for certified fire safety equipment.

## Author

**Sisira TS**, AI & ML Engineering student, Kerala, India
[GitHub](https://github.com/sisirats005-ux) · [LinkedIn](https://www.linkedin.com/in/sisirats/)
