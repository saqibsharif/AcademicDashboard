# Academic Dashboard

A local dashboard for professors to track student task submissions and send email reminders.

---

## Requirements

- Python 3.9 or higher
- Internet connection (only for sending emails)

---

## Setup on a New Machine

### Step 1 — Install Python

**Mac:** Download from [python.org](https://python.org) and run the installer.

**Windows:** Download from [python.org](https://python.org). During installation, check **"Add Python to PATH"**.

---

### Step 2 — Install Dependencies

Open **Terminal** (Mac) or **Command Prompt** (Windows) and run:

```
pip install streamlit pandas openpyxl
```

---

### Step 3 — Configure Email

Open `.streamlit/secrets.toml` and fill in your Gmail credentials:

```
SENDER_EMAIL = "your_email@gmail.com"
APP_PASSWORD  = "xxxx xxxx xxxx xxxx"
```

> **Getting an App Password:** Go to [myaccount.google.com](https://myaccount.google.com) → Security → 2-Step Verification → App Passwords. Generate one for "Mail".

---

### Step 4 — Add Your Data

Replace the sample Excel files in the `data/` folder with your own.

Each `.xlsx` file represents one subject and must have two sheets:

**Sheet 1 — Tasks**
| Task Name | Due Date | Description |
|-----------|----------|-------------|
| Assignment 1 | 2026-05-10 | Description here |

**Sheet 2 — Students**
| Student Name | Email | Task | Submitted |
|--------------|-------|------|-----------|
| John Doe | john@email.com | Assignment 1 | No |

> File name becomes the subject name (e.g. `Computer_Science.xlsx` → "Computer Science").

---

### Step 5 — Run the Dashboard

**Mac:** Double-click `Launch Dashboard.command`

> First time only: right-click → Open → Open (to bypass the security warning).

**Windows:** Double-click `Launch Dashboard.bat`

The dashboard opens automatically at `http://localhost:8501`.

To stop it, close the terminal window that opened.

---

## Folder Structure

```
ProgrammingInDataScience/
├── app.py                        ← Main dashboard
├── create_sample_data.py         ← Generates sample Excel files
├── Launch Dashboard.command      ← One-click launcher (Mac)
├── Launch Dashboard.bat          ← One-click launcher (Windows)
├── requirements.txt
├── data/
│   ├── Mathematics.xlsx
│   ├── Physics.xlsx
│   └── ...
└── .streamlit/
    ├── config.toml               ← Theme settings
    └── secrets.toml              ← Email credentials (private)
```
