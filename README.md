# Student Management System (Flask + PostgreSQL)

A role-based Student Management System built with **Flask** and **PostgreSQL**. It supports student CRUD, marks management, bulk operations, reporting, audit logs, and a **3-level approval workflow** for sensitive edits.

> **Repo note**: the application code lives inside the `Student-management-system-main/` subfolder.

---

## Key Features

- **Authentication + Email OTP step** (login generates a 6‑digit OTP sent via SMTP)
- **Role-Based Access Control (RBAC)** with 5 roles: `superadmin`, `admin`, `auditor`, `clerk`, `student`
- **3-Level Approval Workflow**: Clerk/Admin → Auditor verification → Admin/Superadmin final approval (applies to DB)
- **Student Management**: add/edit/delete, recycle bin, search
- **Marks Management**: 10th/12th + semester marks
- **Reports**: filterable PDF report generation
- **Audit / Activity Logs**

> Authenticator-app (QR/TOTP) “2FA Settings” was removed from the UI/routes. Login still uses **Email OTP**.

---

## Tech Stack

- **Python**: 3.11 recommended
- **Backend**: Flask
- **Database**: PostgreSQL
- **Email**: SMTP (Gmail supported via App Password)

---

## Roles (What Each Role Can Do)

| Role | Typical Access |
|------|-----------------|
| `superadmin` | Change roles, user management, view logs, **final approvals** |
| `admin` | Reports/dashboard, activity views, **final approvals** |
| `auditor` | Verify pending changes (middle step), view audit logs |
| `clerk` | Add/edit/delete students, bulk upload, add marks (creates pending change requests) |
| `student` | Minimal access (no admin features) |

For the full permission matrix, see `Student-management-system-main/PERMISSIONS_MATRIX.md`.

---

## 3-Level Approval Workflow (How It Works)

1. **Clerk/Admin submits** an add/edit request → stored into `pending_changes` with status `pending`
2. **Auditor verifies** → status becomes `auditor_verified` (or `rejected_by_auditor`)
3. **Admin/Superadmin final approves** → status becomes `admin_approved` and the change is applied to main tables

Guide: `Student-management-system-main/3_LEVEL_APPROVAL_WORKFLOW_GUIDE.md`

---

## Setup (Windows PowerShell)

### 1) Create & activate virtual environment

From the repository root (the folder that contains `.venv/` and the inner `Student-management-system-main/` folder):

```powershell
cd "<repo-root>"

# Create venv (only once)
python -m venv .venv

# Allow running Activate.ps1 for this terminal only
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass

# Activate venv
.\.venv\Scripts\Activate.ps1
```

### 2) Install dependencies

```powershell
cd .\Student-management-system-main
python -m pip install -r requirements.txt
```

### 3) Configure environment variables

Copy `.env.example` → `.env` inside the inner app folder:

```powershell
Copy-Item .env.example .env
```

Edit `.env` and set:

- `SECRET_KEY` (any long random string)
- PostgreSQL connection:
  - `DB_HOST`, `DB_PORT`, `DB_DATABASE`, `DB_USER`, `DB_PASSWORD`
- Email OTP (SMTP):
  - `EMAIL_DELIVERY=smtp`
  - `SMTP_SERVER=smtp.gmail.com`
  - `SMTP_PORT=587`
  - `SENDER_EMAIL=your_gmail@gmail.com`
  - `SENDER_PASSWORD=your_gmail_app_password` (16 characters)

**Generate a SECRET_KEY (example):**

```powershell
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

### 4) Create DB schema + seed roles

Make sure the Postgres database exists (e.g. `student_management`) and credentials in `.env` are correct, then:

```powershell
python db.py
python init_db.py
```

### 5) Run the app

```powershell
python app.py
```

Open:
- `http://127.0.0.1:5000/login`

---

## Email OTP Notes (Gmail)

If you see SMTP error `535 5.7.8 BadCredentials`, you must use a **Gmail App Password**:

1. Turn on **2-Step Verification** on the Gmail account
2. Create an **App Password** for Mail
3. Put that 16‑character app password into `SENDER_PASSWORD`

**Dev shortcut (no real email):**
- Set `EMAIL_DELIVERY=console` in `.env` to print OTPs/reset links in the server console.

---

## Creating Users + Assigning Roles

1. Create users via the UI (`/register`)
2. Assign roles via the helper script:

```powershell
python set_user_role.py --email "user@example.com" --role superadmin
python set_user_role.py --email "user@example.com" --role admin
python set_user_role.py --email "user@example.com" --role auditor
python set_user_role.py --email "user@example.com" --role clerk
python set_user_role.py --email "user@example.com" --role student
```

---

## Troubleshooting

- **Module not found**: ensure you’re using the venv python (`(.venv)` shown in terminal) and rerun `python -m pip install -r requirements.txt`
- **DB connection error**: confirm `.env` DB values and that Postgres is running
- **Port 5000 already used**: stop the other process or change the port in `app.py`
- **Flask-Limiter in-memory warning**: OK for local development (configure a real store for production)

---

## Useful Docs in This Repo

- `Student-management-system-main/START_HERE.md` (Reports feature quick start)
- `Student-management-system-main/3_LEVEL_APPROVAL_WORKFLOW_GUIDE.md`
- `Student-management-system-main/PERMISSIONS_MATRIX.md`
- `Student-management-system-main/REPORTS_USER_GUIDE.md`
- `Student-management-system-main/50_FORMS_QUICK_START.md`
