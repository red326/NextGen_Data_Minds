# NextGen Data Minds

A community platform built with Flask for the **NextGen Data Minds** student tech community. It provides a public-facing website for community members and an admin dashboard for managing the community.

## Features

### Public Site
- **Landing Page** — Hero section with stats, features overview, member showcase, and upcoming events
- **Members Directory** — Browse community members with search and pagination
- **Events** — View upcoming/past events with RSVP functionality
- **About Us** — Learn about the community
- **Contact** — Contact form that stores submissions in the database
- **Apply** — Membership application form
- **Join Modal** — Social links to WhatsApp, Discord, Instagram, and more

### Admin Dashboard (`/admin`)
- **Dashboard** — Overview with member, event, and RSVP counts, plus recent members
- **Members Management** — CRUD operations with avatar upload and social links
- **Events Management** — Create/edit/delete events with banners, date, type, tags, and attendee count
- **RSVPs** — View event RSVPs with search, delete, and optional Google Form integration
- **Analytics** — Role distribution chart and aggregate stats
- **Settings** — Admin profile/password management and site-wide settings (social URLs, footer, contact info, etc.)

## Tech Stack

- **Backend:** Python, Flask, Flask-SQLAlchemy, Flask-Login, Flask-WTF
- **Database:** SQLite (default, can be swapped to PostgreSQL/MySQL via `DATABASE_URL`)
- **Frontend:** HTML/CSS (custom), JavaScript, Font Awesome, Google Fonts (Inter)
- **File Storage:** Local filesystem under `static/uploads/`

## Project Structure

```
nextgen-data-minds/
├── app.py                  # Application factory and entry point
├── config.py               # Configuration (secret key, DB URI, upload folder)
├── requirements.txt        # Python dependencies
├── .gitignore
├── database/
│   └── database.db         # SQLite database (gitignored)
├── models/
│   ├── __init__.py         # db instance and model imports
│   ├── admin.py            # Admin model (Flask-Login UserMixin)
│   ├── application.py      # Membership application model
│   ├── event.py            # Event model
│   ├── member.py           # Member model
│   ├── rsvp.py             # RSVP model
│   └── setting.py          # Site-wide key-value settings model
├── routes/
│   ├── __init__.py         # Empty (blueprint init)
│   ├── home.py             # Public-facing routes
│   └── admin.py            # Admin dashboard routes
├── static/
│   ├── css/
│   │   ├── style.css       # Public site styles
│   │   └── admin.css       # Admin panel styles
│   ├── js/
│   │   ├── script.js       # Public site JavaScript
│   │   └── admin.js        # Admin panel JavaScript
│   ├── images/             # Logo and background images
│   └── uploads/            # Uploaded avatars and event banners (gitignored)
└── templates/
    ├── base.html           # Base layout with nav, modals, footer
    ├── index.html          # Landing page
    ├── about.html          # About page
    ├── events.html         # Events listing
    ├── members.html        # Members directory
    ├── contact.html        # Contact page
    ├── community.html      # Community/redirect page
    └── admin/
        ├── layout.html     # Admin base layout
        ├── login.html      # Admin login
        ├── dashboard.html  # Admin dashboard
        ├── members.html    # Admin member CRUD
        ├── events.html     # Admin event CRUD
        ├── rsvps.html      # RSVP management
        ├── analytics.html  # Analytics page
        └── settings.html   # Site settings
```

## Installation

### Prerequisites
- Python 3.9+
- pip

### Setup

```bash
# 1. Clone the repository
git clone https://github.com/your-username/nextgen-data-minds.git
cd nextgen-data-minds

# 2. Create a virtual environment
python -m venv venv
# On Windows:
venv\Scripts\activate
# On Linux/macOS:
source venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. (Optional) Set environment variables
set SECRET_KEY=your-secret-key           # Random secret (auto-generated if omitted)
set DATABASE_URL=sqlite:///database.db   # Or PostgreSQL/MySQL URI
set ADMIN_USERNAME=admin                 # Default admin username
set ADMIN_EMAIL=admin@nextgendataminds.com
set ADMIN_PASSWORD=admin123              # Change in production!

# 5. Run the application
python app.py
```

The app will be available at `http://127.0.0.1:5000`.

### Default Admin Credentials
- **URL:** `http://127.0.0.1:5000/admin`
- **Username:** `admin`
- **Password:** `admin123`

> **⚠️ Change these immediately in production** via the Admin Settings panel or by setting `ADMIN_USERNAME`, `ADMIN_EMAIL`, and `ADMIN_PASSWORD` environment variables.

## Configuration

All configuration lives in `config.py`. Key options:

| Variable | Default | Description |
|---|---|---|
| `SECRET_KEY` | Random 32-byte hex | Flask session signing key |
| `DATABASE_URL` | `sqlite:///database/database.db` | Database connection string |
| `UPLOAD_FOLDER` | `static/uploads/` | Directory for uploaded files |
| `MAX_CONTENT_LENGTH` | 16 MB | Maximum upload file size |
| `ADMIN_USERNAME` | `admin` | Default admin username |
| `ADMIN_EMAIL` | `admin@nextgendataminds.com` | Default admin email |
| `ADMIN_PASSWORD` | `admin123` | Default admin password |

## Usage

### Managing Members
1. Log in to `/admin`
2. Go to **Members** → **Add Member**
3. Fill in name, role, email, status, avatar, and social links
4. Members appear on the public Members page and Home page

### Managing Events
1. Go to **Events** → **Add Event**
2. Set title, description, date/time, type, tag, and optional banner
3. Mark as **Featured** to highlight it on the home page
4. Members can RSVP directly from event cards

### Site Settings
1. Go to **Settings**
2. Update social media links, footer content, contact info, etc.
3. Changes apply site-wide immediately

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | `/apply` | Submit a membership application |
| POST | `/contact/submit` | Submit a contact form message |
| POST | `/rsvp` | RSVP for an event |

All return JSON responses with `{ "success": true/false, "message": "..." }`.

## Development

The app runs in debug mode by default. SQLite database and uploaded files are created automatically on first run.

To reset the database, delete `database/database.db` and restart the app.

## License

MIT
