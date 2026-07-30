# PythonAnywhere Deployment Guide for Fajid Asset Management

Project URL: **fajidwork.pythonanywhere.com**  
Username: **fajidwork**

---

## Step 1: Push Local Project to GitHub

*(Already completed)*
```bash
git push -u origin main
```

---

## Step 2: Set Up Project in PythonAnywhere Bash Console

1. Log into [PythonAnywhere](https://www.pythonanywhere.com/).
2. Open a **Bash** Console from the **Consoles** tab.
3. Run these commands line-by-line:

```bash
# 1. Clone your repository
git clone https://github.com/salmankcsiju/fajid.git fajid
cd fajid

# 2. Create and Activate Virtual Environment
python3 -m venv venv
source venv/bin/activate

# 3. Install Dependencies
pip install --upgrade pip
pip install -r requirements.txt

# 4. Database Migrations & Admin User
python manage.py migrate
python manage.py createsuperuser

# 5. Collect Static Files
python manage.py collectstatic --noinput
```

---

## Step 3: Web Tab Configuration Values

In the PythonAnywhere **Web** tab:

### 1. Code Section
- **Source code:** `/home/fajidwork/fajid`
- **Working directory:** `/home/fajidwork/fajid`

### 2. Virtualenv Section
- **Path:** `/home/fajidwork/fajid/venv`

### 3. WSGI configuration file
Click on `/var/www/fajidwork_pythonanywhere_com_wsgi.py` and replace all content with:

```python
import os
import sys

# Add your project directory to python path
path = '/home/fajidwork/fajid'
if path not in sys.path:
    sys.path.append(path)

# Set environment variables
os.environ['DJANGO_SETTINGS_MODULE'] = 'fajid.settings'

# Import Django WSGI application
from django.core.wsgi import get_wsgi_application
application = get_wsgi_application()
```

### 4. Static files Section
Add these 2 entries under **Static files**:

| URL | Directory |
|---|---|
| `/static/` | `/home/fajidwork/fajid/staticfiles` |
| `/media/` | `/home/fajidwork/fajid/media` |

---

## Step 4: Reload

Click the green **Reload fajidwork.pythonanywhere.com** button at the top!
