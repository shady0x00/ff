# LifeFlow — Blood Donation Web Application

A production-ready blood donation management system built with Flask and vanilla JavaScript.

## Features

- **User Authentication** — Registration, login, secure password hashing, session management
- **Donor Profiles** — Blood type, location, phone, availability status
- **Blood Requests** — Create and manage urgent blood requests with urgency levels
- **Smart Matching** — Automatically matches donors to requests based on blood type compatibility
- **Admin Dashboard** — Full oversight with user/request management and statistics
- **Search & Filter** — Find donors by blood type and location
- **Notifications** — Alerts when matching requests exist for a donor's blood type
- **Responsive UI** — Clean, modern medical-themed design for mobile and desktop

## Tech Stack

- **Backend:** Python / Flask
- **Database:** SQLite (via SQLAlchemy ORM)
- **Frontend:** HTML5, CSS3, Vanilla JavaScript
- **Auth:** Flask-Login + Werkzeug password hashing

## Quick Start

### 1. Clone and navigate

```bash
cd fawzy
```

### 2. Create a virtual environment

```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the application

```bash
python app.py
```

The app starts at **http://localhost:5001**

> **Note:** The app uses port **5001** instead of 5000 because macOS's AirPlay Receiver occupies port 5000 by default. If you'd like to use port 5000, either disable AirPlay Receiver in *System Settings → General → AirDrop & Handoff*, or change the port in `app.py`.

## Test Accounts

The database is automatically seeded with example data on first run:

| Username    | Password      | Role  | Blood Type |
|-------------|---------------|-------|------------|
| admin       | admin123      | Admin | —          |
| ahmed_m     | password123   | Donor | A+         |
| sara_k      | password123   | Donor | O-         |
| omar_h      | password123   | Donor | B+         |
| fatima_a    | password123   | Donor | AB+        |
| youssef_s   | password123   | Donor | O+         |
| layla_n     | password123   | Donor | A-         |

## Project Structure

```
fawzy/
├── app.py                 # Flask application (routes, API, config)
├── models.py              # SQLAlchemy database models
├── requirements.txt       # Python dependencies
├── README.md
├── static/
│   ├── css/
│   │   └── style.css      # All styles (responsive, animations)
│   └── js/
│       └── main.js        # Frontend logic (API calls, DOM updates)
└── templates/
    ├── base.html           # Layout template (navbar, footer, flash)
    ├── home.html           # Landing page with hero + features
    ├── login.html           # Login form
    ├── register.html        # Registration form
    ├── dashboard.html       # Donor dashboard (profile, history, alerts)
    ├── profile.html         # Edit donor profile
    ├── donors.html          # Donor directory with filters
    ├── requests.html        # Blood requests + create modal + matching
    └── admin.html           # Admin panel (stats, users, requests tables)
```

## Pages

| Page         | URL           | Description                          |
|--------------|---------------|--------------------------------------|
| Home         | `/`           | Landing page with hero section       |
| Register     | `/register`   | Create a new account                 |
| Login        | `/login`      | Sign in                              |
| Dashboard    | `/dashboard`  | Donor overview, history, alerts      |
| Profile      | `/profile`    | Edit donor profile                   |
| Donors       | `/donors`     | Search and filter donors             |
| Requests     | `/requests`   | View/create blood requests           |
| Admin        | `/admin`      | Admin panel (admin only)             |
