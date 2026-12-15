# CRM Online University

A web CRM for running an online university: administrators set up programs, courses, terms and class groups, instructors take attendance and grade work, and students follow their own progress.

## About

The system has three roles. Administrators manage programs, courses, terms, course offerings, people and enrollments, and they plan the weekly class schedule with room and instructor conflict checks. Instructors run only their own offerings: they take attendance per class session, define weighted assessments, enter scores in a gradebook and answer student requests. Students see their courses, attendance, weighted grades with letter results, and the weekly schedule, and they can send absence-excuse, grade-review or general requests. Every request decision and every new grade or absence creates an in-app notification. Analytics show attendance and grade percentages per offering, the letter-grade distribution and students at risk, and attendance, gradebook and student lists can be exported as CSV.

Stack: Django 5.2, PostgreSQL (SQLite for local development), Docker, WhiteNoise, Gunicorn, plain CSS and a little vanilla JavaScript.

## Screenshots

## How to run

### Local

Requires Python 3.12.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Edit `.env`: set `SECRET_KEY` to a long random string and `DEBUG=True`. Leave `DATABASE_URL` empty to use SQLite.

```bash
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Open http://127.0.0.1:8000/ and log in with the superuser email. Emails (account setup and password reset links) are printed to the console unless `EMAIL_HOST` is set.

### Docker

Requires Docker with the Compose plugin.

```bash
cp .env.example .env
```

Edit `.env`: set `SECRET_KEY`, `ALLOWED_HOSTS=localhost,127.0.0.1`, `POSTGRES_DB`, `POSTGRES_USER` and `POSTGRES_PASSWORD`. Keep `DEBUG=False`.

```bash
docker compose up --build -d
docker compose exec web python manage.py createsuperuser
```

Open http://localhost:8000/. Migrations run automatically when the web container starts. Stop everything with `docker compose down` (add `-v` to also delete the database volume).
