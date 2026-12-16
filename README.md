# CRM Online University

## About

A CRM for an online university with three roles: administrator, instructor and student. It covers attendance, weighted grades, a weekly class schedule, student requests and notifications, analytics and CSV export.

Stack: Django 5.2, PostgreSQL / SQLite, plain CSS and vanilla JS, Docker.

## Screenshots

### Desktop

<p align="center"><img src="docs/screenshots/desktop.png" alt="Admin dashboard" width="100%"></p>

### Mobile

<p align="center"><img src="docs/screenshots/mobile.png" alt="Student dashboard on mobile" width="300"></p>

## How to run

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Set `SECRET_KEY` and `DEBUG=True` in `.env`. If `DATABASE_URL` is empty, SQLite is used; for PostgreSQL set `DATABASE_URL=postgres://user:password@localhost:5432/dbname`.
