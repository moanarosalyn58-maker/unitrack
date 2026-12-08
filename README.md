# UniTrack — University Class Management System

A Django + SQLite university class management application with professor and student dashboards, student/subject CRUD, enrollment, attendance capture, reports, and CSV export.

## Requirements
- Python 3.10+
- pip

## Setup
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python manage.py makemigrations accounts students academics attendance
python manage.py migrate
python manage.py seed_unitrack
python manage.py runserver
```
Open http://127.0.0.1:8000/accounts/login/.

## Student registration
Students can create their own accounts at `/accounts/signup/`. The student ID is used as the login username. Public sign-up always creates a Student role; professor accounts must be created by an administrator.

## Demo accounts
- Professor: `professor` / `professor123`
- Student: `2026-3A-001` / `ChangeMe123!`
- Other seeded students use IDs `2026-3A-002` through `2026-3A-008`, password `ChangeMe123!`.

Students should change the initial password immediately from Account → Change password. The seed command is safe to rerun and updates demo attendance.

## Features
- Role-aware authentication and professor/student dashboards
- Student profile CRUD and linked student accounts
- Subject CRUD and enrollment management
- Bulk attendance by subject/date; updates existing records rather than duplicating
- Attendance history, filters, per-enrollment attendance rates, and CSV export
- Responsive Bootstrap 5 interface, Chart.js dashboard chart, Django messages
- Django admin at `/admin/`

## Configuration
Set `SECRET_KEY` and `DEBUG` in `.env`. For deployment, set a strong secret, `DEBUG=False`, configure `ALLOWED_HOSTS`, serve static/media files through a production web server, use HTTPS, and use a production-grade database and backup plan. SQLite is suitable for local/demo and modest single-instance use, not high-concurrency university production.

## Notes
The generated student account's initial password is `ChangeMe123!`. Django's built-in password validators apply to password changes. The application intentionally limits student attendance queries to the authenticated student's linked Student record. Professor-only management and reporting views enforce role checks.

## Class invitation links and professor approval

Professors create a subject/class from **Subjects**. Its detail page displays a unique invitation link. Students can open the link, create a student account, and request to join. Their request appears under **Pending requests** on that class page. The professor can approve or reject it. Only approved enrollments appear in class rosters, student dashboards, and attendance marking.

### Applying the enrollment update to an existing installation

1. Stop the development server with `Ctrl+C`.
2. Back up `db.sqlite3` by copying it to a safe location.
3. Replace the project files with this updated project, keeping your existing `.env` and `db.sqlite3`.
4. Activate your virtual environment and run:

```powershell
python manage.py makemigrations academics
python manage.py migrate
python manage.py check
python manage.py runserver
```

Existing enrollments are assigned the `Approved` status so existing class and attendance records remain available. New invitation-link requests start as `Pending`.

Do not delete `db.sqlite3` when updating an existing installation.
