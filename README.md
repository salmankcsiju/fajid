# Fajid - Internal Employee Asset & Item Management PWA System

**Fajid** is a complete, modern, production-ready Django Progressive Web App (PWA) designed for internal employee asset and item management. It allows system administrators to track employee records, manage hardware/software assets, perform atomic asset assignments, returns, and transfers, generate QR code identification tags, dynamically define category custom fields, and access system audit logs both online and offline.

---

## Key Features

- **Strict Administrator Authentication**: Only staff/superuser administrators can log in. Employees do not have login access.
- **PWA & Offline Capability**: Installable on Android, Desktop Chromium, and iOS. Includes Service Worker caching, offline fallback page, and instant version update notifications.
- **Master Data Management**: Add unlimited asset categories, color-coded labels, brands/manufacturers, asset models, and category-specific custom fields (e.g. RAM, Storage, SIM Plan Type).
- **Atomic Workflows**: Fail-safe database transactions for asset assignment, return, and transfer between employees.
- **Asset Version Audit History**: Every modification, assignment, and status change records a historical audit version snapshot.
- **QR Code Generation**: Automatically generates printable and downloadable QR code images for asset tags.
- **Global Debounced Search**: Fast search across employees, asset codes, serial numbers, categories, brands, and models.
- **Activity Logging**: Full audit trail of admin logins, logouts, asset modifications, and assignment operations.
- **Executive Analytics Dashboard**: Interactive metric cards, status breakdowns, and charts.

---

## Technology Stack

- **Backend**: Python 3.10+, Django 5.x
- **Frontend**: Django Templates, HTML5, CSS3 (Custom Blue SaaS Theme), Vanilla JavaScript (ES6+), Bootstrap 5, Bootstrap Icons, Chart.js
- **PWA**: Web App Manifest (`manifest.json`), Custom Service Worker (`service-worker.js`)
- **Database**: SQLite (Development), PostgreSQL-ready ORM structure
- **Libraries**: Pillow, qrcode, python-dotenv

---

## Folder Structure

```text
fajid/
├── manage.py
├── fajid/
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py
│   └── asgi.py
├── accounts/
│   ├── mixins.py
│   ├── forms.py
│   ├── views.py
│   └── urls.py
├── dashboard/
│   ├── views.py
│   └── urls.py
├── employees/
│   ├── models.py
│   ├── forms.py
│   ├── views.py
│   └── urls.py
├── assets/
│   ├── models.py
│   ├── services.py
│   ├── forms.py
│   ├── views.py
│   └── urls.py
├── activity_logs/
│   ├── models.py
│   ├── utils.py
│   └── views.py
├── core/
│   ├── models.py
│   ├── context_processors.py
│   ├── views.py
│   └── management/commands/seed_data.py
├── templates/
├── static/
│   ├── css/style.css
│   ├── js/main.js
│   ├── js/pwa.js
│   ├── manifest.json
│   └── service-worker.js
├── media/
├── requirements.txt
├── .env.example
└── README.md
```

---

## Installation & Setup Instructions

### 1. Clone & Setup Virtual Environment

#### Windows:
```bash
python -m venv venv
venv\Scripts\activate
```

#### Linux / macOS:
```bash
python3 -m venv venv
source venv/bin/activate
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Environment Variables Setup
Copy `.env.example` to `.env`:
```bash
cp .env.example .env
```

### 4. Database Migration
```bash
python manage.py makemigrations
python manage.py migrate
```

### 5. Create Administrator Account
```bash
python manage.py createsuperuser
```
*(Enter username, email, and password as prompted)*

### 6. Populate Sample Seed Data (Optional)
Seed default categories, brands, models, custom fields, sample employees, assets, and initial assignments:
```bash
python manage.py seed_data
```

### 7. Run Development Server
```bash
python manage.py runserver
```
Access the application at `http://127.0.0.1:8000/login/`.

---

## Running Unit Tests

To run the automated Django test suite:
```bash
python manage.py test
```

---

## PWA & Service Worker Testing

1. Open Chrome/Edge Developer Tools (F12) -> Application tab.
2. Under **Manifest**, verify that `manifest.json` loads with standalone display mode and theme color `#1e3a8a`.
3. Under **Service Workers**, verify that `service-worker.js` is activated.
4. Click the **"Install App"** button in the top navigation bar or browser address bar to install Fajid as a native PWA window.
5. To test offline fallback: Check the "Offline" checkbox in DevTools Service Worker tab or disable Wi-Fi. Navigate through pages to see the styled offline bar and offline page fallback.

---

## PostgreSQL Migration Guidance

To switch from SQLite to PostgreSQL for production deployment:
1. Install `psycopg2-binary` package:
   ```bash
   pip install psycopg2-binary
   ```
2. Update `DATABASES` in `fajid/settings.py` or `.env`:
   ```python
   DATABASES = {
       'default': {
           'ENGINE': 'django.db.backends.postgresql',
           'NAME': 'fajid_db',
           'USER': 'fajid_user',
           'PASSWORD': 'secure_password',
           'HOST': 'localhost',
           'PORT': '5432',
       }
   }
   ```
3. Run `python manage.py migrate`.

---

## License & Support

Developed for internal asset & item management under the **Fajid System Architecture**.
