# CRM Online University

## About

A CRM for an online university with three roles: administrator, instructor and student. It covers attendance, weighted grades, a weekly class schedule, student requests and notifications, analytics and CSV export.

Stack: Django 5.2, PostgreSQL / SQLite, plain CSS and vanilla JS, Docker.


## Screenshots

### Desktop

<p align="center"><img src="https://github.com/user-attachments/assets/1b469c26-9ead-46b2-823f-cea110f8d473" alt="Admin dashboard" width="100%"></p>

### Mobile

<p align="center"><img src="https://github.com/user-attachments/assets/d6ae1db6-4cd4-46ad-bedc-88f829bb82ca" alt="Student dashboard on mobile" width="300"></p>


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
