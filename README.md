<div align="center">

# 🐙 GitHub Activity Tracker

**Real-time GitHub webhook monitoring with MongoDB storage**

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://python.org)
[![Flask](https://img.shields.io/badge/Flask-3.0-green.svg)](https://flask.palletsprojects.com)
[![MongoDB](https://img.shields.io/badge/MongoDB-Ready-brightgreen.svg)](https://mongodb.com)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

[Features](#features) • [Quick Start](#quick-start) • [API](#api-endpoints) • [Deployment](#deployment)

</div>

---

## Features

- 📡 **Webhook Receiver** — Captures push, pull request, and merge events
- 🗄️ **MongoDB Storage** — Persistent event storage with timestamps
- 🔄 **Auto-refresh UI** — Real-time updates every 15 seconds
- 🔐 **Signature Verification** — HMAC-SHA256 security validation
- ⚡ **Rate Limiting** — Built-in protection against abuse
- 🚀 **Production Ready** — Gunicorn-compatible, environment-based config

---

## Quick Start

### Prerequisites

- Python 3.8+
- MongoDB (local or Atlas)

### Installation

```bash
# Clone repository
git clone https://github.com/pallab03-ai/webhook-repo.git
cd webhook-repo

# Create virtual environment
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # macOS/Linux

# Install dependencies
pip install -r requirements.txt


# Configure environment
cp .env.example .env
# Edit .env with your MongoDB URI
```

### Run Locally

```bash
python app.py
```

Open **http://localhost:5000** in your browser.

---

## Project Structure

```
webhook-repo/
├── app.py              # Flask application
├── requirements.txt    # Dependencies
├── .env.example        # Environment template
├── templates/
│   └── index.html      # Web UI
└── static/
    └── style.css       # Styling
```

---

## API Endpoints

| Endpoint   | Method | Description             |
| ---------- | ------ | ----------------------- |
| `/`        | GET    | Web dashboard           |
| `/webhook` | POST   | GitHub webhook receiver |
| `/events`  | GET    | JSON API for all events |
| `/health`  | GET    | Health check            |

---

## GitHub Webhook Setup

1. Go to your repository → **Settings** → **Webhooks**
2. Click **Add webhook**
3. Configure:
   - **Payload URL**: `https://your-app.com/webhook`
   - **Content type**: `application/json`
   - **Secret**: Same as `GITHUB_WEBHOOK_SECRET`
   - **Events**: Pushes, Pull requests
4. Save

---

## Deployment

### Render

```bash
# Build command
pip install -r requirements.txt

# Start command
gunicorn app:app
```

### Docker

```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY . .
RUN pip install -r requirements.txt
CMD ["gunicorn", "app:app", "-b", "0.0.0.0:5000"]
```

---

## Event Format

```json
{
  "action": "push",
  "author": "username",
  "branch": "main",
  "timestamp": "2024-01-30T12:00:00Z"
}
```

**Action Types:** `push` | `pull_request` | `merge`

---

## Rate Limits

| Endpoint   | Limit            |
| ---------- | ---------------- |
| `/webhook` | 100/hour         |
| `/events`  | 30/minute        |
| Default    | 200/day, 50/hour |

---

## License

MIT License — feel free to use for learning and development.

---

<div align="center">
Made with ❤️ for GitHub webhook tracking
</div>
