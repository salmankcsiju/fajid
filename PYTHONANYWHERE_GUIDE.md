# PythonAnywhere Deployment Guide for Fajid Asset Management

Follow these simple steps to deploy your **Fajid** project to PythonAnywhere after pushing to GitHub/GitLab.

---

## Step 1: Push Local Project to GitHub / GitLab

Run the following commands in your local project directory:

```bash
git add .
git commit -m "Initial commit - Ready for PythonAnywhere deployment"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO_NAME.git
git push -u origin main
```

---

## Step 2: Set Up Project on PythonAnywhere

1. Log into your [PythonAnywhere Account](https://www.pythonanywhere.com/).
2. Go to the **Consoles** tab and open a **Bash** console.

### 1. Clone your repository:
```bash
git clone https://github.com/YOUR_USERNAME/YOUR_REPO_NAME.git fajid
cd fajid
```

### 2. Create and Activate Virtual Environment:
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies:
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

---

## Step 3: Run Database Migrations & Collect Static Files

In the PythonAnywhere console (with virtual environment active):

```bash
# Run Database Migrations
python manage.py migrate

# Create Admin User
python manage.py createsuperuser

# Collect Static Files
python manage.py collectstatic --noinput
```

---

## Step 4: Configure Web App on PythonAnywhere

1. Go to the **Web** tab on PythonAnywhere navigation header.
2. Click **Add a new web app**.
3. Choose **Manual configuration** (select Python version, e.g., **Python 3.10** or **3.11**).

### Configure Web App Settings:

- **Source Code Path:** `/home/YOUR_USERNAME/fajid`
- **Working Directory:** `/home/YOUR_USERNAME/fajid`
- **Virtualenv Path:** `/home/YOUR_USERNAME/fajid/venv`

---

## Step 5: Configure WSGI File

1. Under the **Code** section on the Web tab, click on the link to edit **WSGI configuration file** (e.g. `/var/www/YOUR_USERNAME_pythonanywhere_com_wsgi.py`).
2. Delete everything inside and paste the following snippet:

```python
import os
import sys

# Add your project directory to python path
path = '/home/YOUR_USERNAME/fajid'
if path not in sys.path:
    sys.path.append(path)

# Set environment variables
os.environ['DJANGO_SETTINGS_MODULE'] = 'fajid.settings'

# Import Django WSGI application
from django.core.wsgi import get_wsgi_application
application = get_wsgi_application()
```
*(Replace `YOUR_USERNAME` with your actual PythonAnywhere username)*. Save the file.

---

## Step 6: Configure Static & Media Files Mapping

Under the **Static files** section of the Web tab, add these mappings:

| URL | Path |
|---|---|
| `/static/` | `/home/YOUR_USERNAME/fajid/staticfiles` |
| `/media/` | `/home/YOUR_USERNAME/fajid/media` |

---

## Step 7: Reload Web App

Click the green **Reload YOUR_USERNAME.pythonanywhere.com** button at the top of the Web tab.

Visit `https://YOUR_USERNAME.pythonanywhere.com` to see your deployed website! 🚀
