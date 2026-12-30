<div align="center">

# 💼 ApplyTrack

### Internship Application Manager

**Track every application, interview round, and offer — across multiple users — all in one glassy dashboard.**

<br>

![Python](https://img.shields.io/badge/Python-3.9+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.x-000000?style=for-the-badge&logo=flask&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-3-003B57?style=for-the-badge&logo=sqlite&logoColor=white)
![Tailwind](https://img.shields.io/badge/Tailwind-CSS-38BDF8?style=for-the-badge&logo=tailwindcss&logoColor=white)
![Chart.js](https://img.shields.io/badge/Chart.js-4-FF6384?style=for-the-badge&logo=chartdotjs&logoColor=white)
![FontAwesome](https://img.shields.io/badge/FontAwesome-6-CC4B37?style=for-the-badge&logo=fontawesome&logoColor=white)

</div>

---

## 📌 Overview

**ApplyTrack** is a full-stack, multi-user web application for managing internship applications. Every user gets their own private pipeline: log the companies you apply to, track each status from *Applied* to *Selected*, schedule interview rounds, and watch it all roll up into a live statistics dashboard.

Built with **Flask**, raw **SQLite**, **Tailwind CSS**, and **Chart.js**, ApplyTrack is both a learning project and a practical tool — many people can share the same device or deployment, each with their own account and their own data, all wrapped in a glassmorphism dark UI.

---

## ✨ Features

| Feature | Description |
|---|---|
| **👥 Multi-User Accounts** | Register / log in / log out with email + password. Passwords are salted & hashed; sessions are server-side; each user only ever sees their own applications. |
| **📝 Applications Manager** | Full CRUD — add, edit, and delete applications with company, role, status, interview date, and free-form notes. |
| **🏷️ Status Tracking** | Four states: *Applied*, *Interview*, *Rejected*, *Selected* — plus an instant "Quick Update" dropdown that changes status without a page reload. |
| **📅 Interview Rounds** | One-to-many relationship: log multiple rounds per application (coding test, recruiter call, on-site…). Adding a round auto-advances the application to *Interview*. |
| **📊 Live Dashboard** | Stat cards (total, interviews + invite rate, offers + success rate, rejected), a Chart.js doughnut pipeline chart, an **Upcoming Interviews** panel, and a "Recently Added" list. |
| **🔍 Search & Filter** | Keyword search across company, role, and notes, combined with status filtering — all on parameterized SQL. |
| **🌌 Glassmorphism UI** | Dark gradient background with blurred light orbs, frosted-glass panels, glowing gradient buttons, and a fully responsive layout. |

---

## 🛠️ Tech Stack

```
Backend        Python 3.9+ · Flask
Database       SQLite (raw SQL via the sqlite3 module, parameterized queries)
Authentication Flask Sessions · salted SHA-256 password hashing
Frontend       HTML · CSS · JavaScript (ES6+) · Tailwind CSS (CDN)
Visualization  Chart.js 4 · FontAwesome 6
Dev Tools      VS Code · pip · Git
```

---

## 📂 Project Structure

```
ApplyTrack/
├── app.py              # Flask application: auth, sessions, all routes & JSON API
├── db.py               # SQLite schema, migrations & default-account seeding
├── applytrack.db       # SQLite database file (auto-created on first run)
├── .gitignore
├── README.md
│
├── templates/          # Jinja2 HTML templates
│   ├── auth_base.html  # Shared glassmorphic layout for the auth pages
│   ├── login.html      # Login page
│   ├── register.html   # Registration page
│   ├── base.html       # Master layout (navbar, user chip + logout, flash toasts)
│   ├── dashboard.html  # Stat cards, doughnut chart, upcoming interviews
│   └── applications.html # Application cards, filters, modals & interview rounds
│
└── static/
    ├── style.css       # Glassmorphism component styles (panels, badges, inputs)
    └── script.js       # Modals, card expand/collapse, async quick-status updates
```

---

## 🚀 Getting Started

### Prerequisites

- **Python 3.9 or later**
- **pip** (included with Python)

### 1. Clone the Repository

```bash
git clone https://github.com/<your-username>/ApplyTrack.git
cd ApplyTrack
```

### 2. Create a Virtual Environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS / Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

The only third-party dependency is Flask:

```bash
pip install flask
```

### 4. Run the Application

```bash
python app.py
```

> The app starts on **`http://127.0.0.1:5000`** in debug mode.

Open that URL and you'll land on the **Login** page. First time? Click **"Create an account"** — the database and all tables are created automatically on first run.

> **Legacy data note:** if a pre-existing single-user database is migrated into the multi-user setup, a default account is seeded so earlier entries aren't orphaned — email `default@example.com`, password `applytrack`.

---

## 📄 How It Works

### Architecture

ApplyTrack follows a clean **MVC-inspired** pattern within Flask:

```
Browser (HTML/CSS/JS + Tailwind + Chart.js)
          │
          ▼
   Flask Routes  ──►  Jinja2 Templates (HTML views)
          │
          ▼
   sqlite3 (parameterized SQL)  ──►  SQLite Database
          │
          ▼
   Flask Sessions  ──►  authentication & per-user data isolation
```

### Key Components

**`db.py`** — Schema and migrations:
- `users` — id, name, email (unique), salted password hash, created_at.
- `applications` — one row per application; owns `user_id`, `company`, `role`, `status` (CHECK-constrained to the four states), `interview_date`, `notes`, and timestamps.
- `interviews` — many rounds per application (one-to-many, `ON DELETE CASCADE`).
- Migrations add multi-user columns to pre-existing databases and seed a default account exactly once.

**`app.py`** — Flask routes:
- **Auth:** `/register`, `/login`, `/logout` — validation, salted hashing, session management.
- **Page routes:** `/` (dashboard), `/applications` (list with `?search` & `?status` filters).
- **CRUD routes:** `/applications/add`, `/applications/edit/<id>`, `/applications/delete/<id>`, `/applications/<id>/interview/add`, `/applications/<id>/interview/delete/<id>`.
- **JSON API:** `/applications/update_status/<id>` — powers the no-reload "Quick Update" dropdown.
- Every protected route runs through a `@login_required` decorator, and every mutation is checked against an **ownership guard** — you can only ever modify your own rows.

---

## 🖼️ Screenshots

<img width="1902" height="856" alt="Screenshot 2026-12-30 131635" src="https://github.com/user-attachments/assets/d2bec271-1d71-4b63-a4bd-e74e08b0ee51" />
<img width="1905" height="862" alt="Screenshot 2026-12-30 131653" src="https://github.com/user-attachments/assets/99221c66-3cf7-42ed-8498-aa67f574c6cb" />

---

## 🔎 Dashboard & Upcoming Interviews in Detail

When you visit the **Dashboard**, ApplyTrack runs this per-user pipeline:

```sql
-- 1. Aggregate status counts for the logged-in user only
SELECT status, COUNT(*) FROM applications
WHERE user_id = ? GROUP BY status;

-- 2. Pull upcoming interviews: active applications with future dates,
--    joined with the latest logged interview round
SELECT a.company, a.role, a.status, a.interview_date,
       (SELECT i.round_name FROM interviews i
        WHERE i.application_id = a.id
        ORDER BY i.interview_date DESC LIMIT 1) AS round_name
FROM applications a
WHERE a.user_id = ? AND a.status IN ('Applied', 'Interview')
  AND date(a.interview_date) >= date('now', 'localtime')
ORDER BY a.interview_date ASC LIMIT 5;
```

The results power the stat cards (invite rate and success rate are computed in Python), the Chart.js doughnut, and the Upcoming Interviews panel — which shows a "Scheduled" tag for *Applied* apps and the round name for *Interview* apps.

---

## 🔒 Security & Best Practices

- All database access uses **parameterized SQL queries** — no string concatenation, no injection risk.
- Passwords are **never stored in plain text** (salted SHA-256). For a production deployment, upgrade to `bcrypt` or `argon2` and serve over HTTPS.
- **Ownership guards** block any user from editing or deleting another user's applications — even by guessing an application ID.
- Flash messages are used for all user-facing success/error feedback instead of exposing stack traces.
- The `SECRET_KEY` in `app.py` should be replaced with an environment variable in any production deployment, and `debug=True` disabled.

---

## 📁 License

MIT © 2026 — Free to use, modify, and learn from.

---

<div align="center">

**Built with ❤️ using Python · Flask · SQLite · Chart.js**

*For questions or suggestions, open an issue on GitHub.*

</div>
