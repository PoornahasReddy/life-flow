# LifeFlow

Personal productivity and money tracker built with Django and a dark **Liquid Glass** theme featuring purple, blue, and cyan gradients.

## Features
- **Dark Liquid Glass UI:** Frosted translucent cards, ambient gradient orbs, smooth hover states, and responsive layouts.
- **Floating Sidebar:** Icon navigation across every section.
- **Spacious Dashboard:** Live KPI overview, upcoming reminders, and a right-side **Money Health** tracker with a segmented health-bar progress indicator.
- **Dedicated Pages:** Full-page views for **Goals**, **Tasks**, **Planner**, **Money**, and **Reports**.
- **Personal Finance Tracking:** Budget categories, recurring expenses, reminders, and savings analytics (₹).

## Project Structure
- `lifeflow/` — Django project settings, URLs, and WSGI config
- `life/` — Models, views, routes, admin config, and HTML templates
- `static/life/style.css` — Liquid Glass design system and responsive layout rules
- `manage.py` — Django management CLI
- `requirements.txt` — Python dependencies

## Run Locally (macOS / Linux)
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python manage.py makemigrations life
python manage.py migrate
python manage.py runserver
```

Open `http://127.0.0.1:8000` in your browser.
