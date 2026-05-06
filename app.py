import streamlit as st
import pandas as pd
import smtplib
import ssl
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from pathlib import Path

# ── Config ────────────────────────────────────────────────────────────────────
DATA_DIR       = Path("data")
PROFESSOR_NAME = "Prof. Amit Joshi"
COURSE_PERIOD  = "Riga Nordic University"

GRADIENTS = [
    "linear-gradient(135deg,#4338CA,#6366F1)",  # indigo
    "linear-gradient(135deg,#1D4ED8,#3B82F6)",  # blue
    "linear-gradient(135deg,#6D28D9,#8B5CF6)",  # violet
    "linear-gradient(135deg,#0E7490,#06B6D4)",  # cyan
    "linear-gradient(135deg,#0F766E,#14B8A6)",  # teal
]

# ── Page setup ────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Academic Dashboard",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── CSS ───────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
/* ── global ── */
#MainMenu, footer { visibility: hidden; }
.block-container { padding-top: 4rem; padding-bottom: 2rem; }

/* ── ALL Streamlit buttons → white text on indigo gradient ── */
.stButton > button {
    background: linear-gradient(135deg, #6366F1, #4338CA) !important;
    color: white !important;
    border: none !important;
    border-radius: 10px !important;
    font-weight: 600 !important;
    font-size: .88rem !important;
    letter-spacing: .01em !important;
    box-shadow: 0 2px 10px rgba(99,102,241,.30) !important;
    transition: all .18s ease !important;
}
.stButton > button:hover {
    background: linear-gradient(135deg, #4338CA, #312E81) !important;
    box-shadow: 0 5px 20px rgba(99,102,241,.45) !important;
    transform: translateY(-1px) !important;
    color: white !important;
}
.stButton > button:active { transform: translateY(0) !important; }
.stButton > button:disabled {
    background: #E2E8F0 !important;
    color: #94A3B8 !important;
    box-shadow: none !important;
}

/* ── hero header ── */
.hero {
    background: linear-gradient(135deg, #1E1B4B 0%, #3730A3 50%, #4F46E5 100%);
    padding: 2rem 2.5rem;
    border-radius: 18px;
    color: white;
    margin-bottom: 1.5rem;
    box-shadow: 0 12px 40px rgba(55,48,163,.35);
    border: 1px solid rgba(255,255,255,.08);
}
.hero h1 { font-size: 2rem; font-weight: 800; margin: 0; letter-spacing: -.5px; }
.hero p  { margin: .35rem 0 0; opacity: .80; font-size: .95rem; }

/* ── stat summary cards ── */
.stat-row [data-testid="metric-container"] {
    background: white;
    border-radius: 14px;
    padding: .9rem 1.2rem;
    box-shadow: 0 2px 12px rgba(99,102,241,.10);
    border: 1px solid #E0E7FF;
}

/* ── collapsible subject expander (main content only, not sidebar) ── */
.main [data-testid="stExpander"] {
    background: white !important;
    border-radius: 14px !important;
    box-shadow: 0 4px 20px rgba(99,102,241,.13) !important;
    border: 1px solid #E0E7FF !important;
    overflow: hidden !important;
    margin-bottom: .2rem !important;
}
.main [data-testid="stExpander"] details > summary {
    color: white !important;
    font-weight: 700 !important;
    font-size: .95rem !important;
    padding: .95rem 1.2rem !important;
    border-radius: 0 !important;
    list-style: none !important;
    transition: filter .15s ease !important;
}
.main [data-testid="stExpander"] details > summary:hover { filter: brightness(1.12) !important; cursor: pointer !important; }
.main [data-testid="stExpander"] details > summary p { margin: 0 !important; }
.main [data-testid="stExpander"] details > summary svg { fill: white !important; color: white !important; }
.main [data-testid="stExpanderDetails"] { background: white !important; padding: .7rem .8rem .2rem !important; }

/* ── task item row inside card ── */
.task-row {
    background: #F8FAFF;
    border: 1px solid #E8EDFF;
    border-radius: 9px;
    padding: .55rem .75rem;
    margin-bottom: .35rem;
}
.task-row-name { font-weight: 600; font-size: .87rem; color: #1E293B; }
.task-row-due  { font-size: .72rem; color: #94A3B8; margin-top: 2px; }

/* ── task detail banner ── */
.task-banner {
    padding: 1.6rem 2rem;
    border-radius: 16px;
    color: white;
    margin-bottom: 1.5rem;
    box-shadow: 0 8px 28px rgba(0,0,0,.18);
    border: 1px solid rgba(255,255,255,.10);
}
.task-banner .sub-label { font-size: .76rem; opacity: .78; margin-bottom: .25rem; letter-spacing: .04em; text-transform: uppercase; }
.task-banner h2 { margin: 0; font-size: 1.55rem; font-weight: 700; }
.task-banner .due { margin: .5rem 0 0; opacity: .82; font-size: .88rem; }

/* ── progress bar color ── */
.stProgress > div > div > div { background: linear-gradient(90deg, #6366F1, #8B5CF6) !important; }

/* ── status badges ── */
.badge-ok { background:#DCFCE7; color:#166534; padding:4px 13px; border-radius:20px; font-size:.78rem; font-weight:700; border:1px solid #BBF7D0; }
.badge-no { background:#FEE2E2; color:#991B1B; padding:4px 13px; border-radius:20px; font-size:.78rem; font-weight:700; border:1px solid #FECACA; }

/* ── misc ── */
.sent-tag  { color:#059669; font-weight:700; font-size:.85rem; }
.divider   { height:1px; background:#E0E7FF; margin:.6rem 0; }
</style>
""", unsafe_allow_html=True)

# ── Session state ─────────────────────────────────────────────────────────────
_defaults = dict(page="main", subject=None, task=None, email_results={})
for k, v in _defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v

# ── Data loading ──────────────────────────────────────────────────────────────
@st.cache_data
def load_subjects():
    out = {}
    for f in sorted(DATA_DIR.glob("*.xlsx")):
        name = f.stem.replace("_", " ")
        try:
            out[name] = {
                "tasks":    pd.read_excel(f, sheet_name="Tasks"),
                "students": pd.read_excel(f, sheet_name="Students"),
            }
        except Exception:
            pass
    return out

# ── Status update ─────────────────────────────────────────────────────────────
def update_status(subject_name, task_name, student_name, new_status):
    file_path   = DATA_DIR / f"{subject_name.replace(' ', '_')}.xlsx"
    tasks_df    = pd.read_excel(file_path, sheet_name="Tasks")
    students_df = pd.read_excel(file_path, sheet_name="Students")
    mask = (students_df["Student Name"] == student_name) & (students_df["Task"] == task_name)
    students_df.loc[mask, "Submitted"] = new_status
    with pd.ExcelWriter(file_path, engine="openpyxl", mode="w") as writer:
        tasks_df.to_excel(writer, sheet_name="Tasks", index=False)
        students_df.to_excel(writer, sheet_name="Students", index=False)
    load_subjects.clear()

# ── Email ─────────────────────────────────────────────────────────────────────
def send_reminder(sender, pwd, to_addr, to_name, subj, task, due):
    try:
        msg = MIMEMultipart("alternative")
        msg["Subject"] = f"Reminder: {task}"
        msg["From"]    = f"{PROFESSOR_NAME} <{sender}>"
        msg["To"]      = to_addr

        html = f"""
<html><body style="font-family:Arial,sans-serif;max-width:580px;margin:0 auto;padding:20px;">
  <div style="background:linear-gradient(135deg,#4F46E5,#7C3AED);padding:20px 24px;border-radius:12px;color:white;margin-bottom:20px;">
    <h2 style="margin:0;font-size:1.2rem;">📚 Assignment Reminder</h2>
    <p style="margin:4px 0 0;opacity:.85;font-size:.9rem;">{subj}</p>
  </div>
  <p>Dear <strong>{to_name}</strong>,</p>
  <p>This is a reminder that you have <strong>not yet submitted</strong> the following task:</p>
  <div style="background:#F8FAFC;border-left:4px solid #EF4444;padding:14px 16px;border-radius:8px;margin:16px 0;line-height:1.8;">
    <strong>📝 Task:</strong> {task}<br>
    <strong>📅 Due Date:</strong> {due}<br>
    <strong>📖 Subject:</strong> {subj}
  </div>
  <p>Please submit your work as soon as possible. Reach out if you need any assistance.</p>
  <p>Best regards,<br><strong>{PROFESSOR_NAME}</strong></p>
  <hr style="border:none;border-top:1px solid #E2E8F0;margin:20px 0;">
  <p style="font-size:.75rem;color:#94A3B8;">Sent via the Academic Dashboard · automated reminder</p>
</body></html>"""

        msg.attach(MIMEText(html, "html"))
        ctx = ssl.create_default_context()
        with smtplib.SMTP_SSL("smtp.gmail.com", 465, context=ctx) as srv:
            srv.login(sender, pwd)
            srv.sendmail(sender, to_addr, msg.as_string())
        return True, "Sent!"
    except smtplib.SMTPAuthenticationError:
        return False, "Auth failed — check your Gmail address and App Password."
    except Exception as e:
        return False, str(e)

# ── Sidebar ───────────────────────────────────────────────────────────────────
_secret_email = st.secrets.get("SENDER_EMAIL", "")
_secret_pwd   = st.secrets.get("APP_PASSWORD",  "")
_from_secrets = bool(_secret_email and _secret_pwd
                     and _secret_email != "your_gmail@gmail.com")

with st.sidebar:
    st.markdown(f"### 🎓 {PROFESSOR_NAME}")
    st.caption(COURSE_PERIOD)
    st.divider()

    st.markdown("#### ✉️ Email Settings")

    if _from_secrets:
        sender_email = _secret_email
        app_password = _secret_pwd
        st.success(f"Logged in as **{sender_email}**", icon="✅")
        with st.expander("Change credentials"):
            sender_email = st.text_input("Gmail address", value=_secret_email)
            app_password = st.text_input("App Password",  value=_secret_pwd, type="password")
    else:
        st.info(
            "Fill in `.streamlit/secrets.toml` once to avoid re-entering credentials every time.",
            icon="ℹ️",
        )
        sender_email = st.text_input("Gmail address", value=_secret_email, placeholder="you@gmail.com")
        app_password = st.text_input("App Password",  value=_secret_pwd,  placeholder="xxxx xxxx xxxx xxxx", type="password")

    email_ready = bool(sender_email and app_password)
    if not email_ready:
        st.warning("Add credentials to enable sending.", icon="⚠️")

    st.divider()
    if st.button("🔄 Refresh Excel Data", use_container_width=True):
        load_subjects.clear()
        st.rerun()

subjects = load_subjects()

# ── MAIN PAGE ─────────────────────────────────────────────────────────────────
def page_main():
    st.markdown(f"""
    <div class="hero">
        <h1>🎓 Academic Dashboard</h1>
        <p>{PROFESSOR_NAME} &nbsp;·&nbsp; {COURSE_PERIOD} &nbsp;·&nbsp; {len(subjects)} Subjects</p>
    </div>
    """, unsafe_allow_html=True)

    if not subjects:
        st.error("No subject files found in `data/`. Run `python create_sample_data.py` first.")
        return

    # Top-level summary
    total_tasks   = sum(len(d["tasks"]) for d in subjects.values())
    avg_students  = sum(d["students"]["Student Name"].nunique() for d in subjects.values()) // max(len(subjects), 1)
    all_students  = sum(len(d["students"]) for d in subjects.values())
    all_submitted = sum((d["students"]["Submitted"] == "Yes").sum() for d in subjects.values())
    overall_pct   = int(all_submitted / all_students * 100) if all_students else 0

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("📚 Subjects",   len(subjects))
    m2.metric("📝 Total Tasks", total_tasks)
    m3.metric("👥 Students",    avg_students)
    m4.metric("📈 Overall Rate", f"{overall_pct}%")

    st.markdown("---")
    st.markdown("### 📋 Subjects & Tasks")
    st.caption("Click a subject name to collapse or expand its tasks. Click **View →** on a task to see student submissions.")

    subject_list = list(subjects.items())
    rows = [subject_list[i:i+3] for i in range(0, len(subject_list), 3)]

    for row in rows:
        cols = st.columns(3, gap="medium")
        for ci, (subj_name, data) in enumerate(row):
            subj_idx   = list(subjects.keys()).index(subj_name)
            grad       = GRADIENTS[subj_idx % len(GRADIENTS)]
            marker     = f"sm{subj_idx}"          # unique CSS hook for this subject
            tasks_df   = data["tasks"]
            stud_df    = data["students"]
            n_students = stud_df["Student Name"].nunique()
            label      = f"📖 {subj_name}  ·  {len(tasks_df)} Tasks  ·  {n_students} Students"

            with cols[ci]:
                with st.expander(label, expanded=False):
                    # Inject per-subject gradient via CSS :has() — targets the expander
                    # that contains this hidden marker span.
                    st.markdown(f"""
                    <style>
                    [data-testid="stExpander"]:has(.{marker}) > details > summary {{
                        background: {grad} !important;
                    }}
                    </style>
                    <span class="{marker}" style="display:none;"></span>
                    """, unsafe_allow_html=True)

                    for _, tr in tasks_df.iterrows():
                        t_name  = tr["Task Name"]
                        t_due   = tr["Due Date"]
                        t_stud  = stud_df[stud_df["Task"] == t_name]
                        n_sub   = int((t_stud["Submitted"] == "Yes").sum())
                        n_tot   = len(t_stud)
                        pct     = n_sub / n_tot if n_tot else 0
                        badge_bg  = "#DCFCE7" if pct == 1 else ("#FEF9C3" if pct >= .5 else "#FEE2E2")
                        badge_clr = "#166534" if pct == 1 else ("#854D0E" if pct >= .5 else "#991B1B")

                        ca, cb = st.columns([4, 1])
                        with ca:
                            st.markdown(f"""
                            <div class="task-row">
                              <div class="task-row-name">{t_name}</div>
                              <div class="task-row-due">📅 Due: {t_due}</div>
                            </div>""", unsafe_allow_html=True)
                        with cb:
                            st.markdown(
                                f'<div style="background:{badge_bg};color:{badge_clr};font-weight:700;'
                                f'font-size:.82rem;text-align:center;padding:5px 4px;border-radius:8px;margin-top:4px;">'
                                f'{n_sub}/{n_tot}</div>',
                                unsafe_allow_html=True,
                            )

                        if st.button("View →", key=f"v_{subj_name}_{t_name}", use_container_width=True):
                            st.session_state.subject = subj_name
                            st.session_state.task    = t_name
                            st.session_state.page    = "task"
                            st.rerun()

# ── TASK DETAIL PAGE ──────────────────────────────────────────────────────────
def page_task():
    subj = st.session_state.subject
    task = st.session_state.task

    if not subj or subj not in subjects:
        st.session_state.page = "main"
        st.rerun()
        return

    data     = subjects[subj]
    tasks_df = data["tasks"]
    stud_df  = data["students"]

    task_row  = tasks_df[tasks_df["Task Name"] == task]
    due       = str(task_row["Due Date"].values[0])  if len(task_row) else "N/A"
    desc      = task_row["Description"].values[0]    if len(task_row) and "Description" in tasks_df.columns else ""

    task_stud = stud_df[stud_df["Task"] == task].reset_index(drop=True)
    total     = len(task_stud)
    n_sub     = int((task_stud["Submitted"] == "Yes").sum())
    n_pend    = total - n_sub
    pct       = n_sub / total if total else 0

    grad = GRADIENTS[list(subjects.keys()).index(subj) % len(GRADIENTS)]

    # Back button
    if st.button("← Back to Dashboard"):
        st.session_state.page = "main"
        st.rerun()

    # Task banner
    st.markdown(f"""
    <div class="task-banner" style="background:{grad};">
        <div class="sub-label">📖 {subj}</div>
        <h2>📝 {task}</h2>
        <div class="due">📅 Due: {due}{f" &nbsp;·&nbsp; {desc}" if desc else ""}</div>
    </div>
    """, unsafe_allow_html=True)

    # Stats row
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("👥 Total Students", total)
    m2.metric("✅ Submitted",       n_sub)
    m3.metric("⏳ Pending",         n_pend)
    m4.metric("📈 Completion",      f"{pct:.0%}")

    st.progress(pct, text=f"Submission Progress — {n_sub} of {total} students")

    pending_students = task_stud[task_stud["Submitted"] != "Yes"]
    _, btn_col, _ = st.columns([6, 3, 4])
    with btn_col:
        send_all = st.button(
            f"📧 Send Reminder to All Pending ({len(pending_students)})",
            use_container_width=True,
            disabled=not email_ready or len(pending_students) == 0,
            help="Configure email credentials in the sidebar first." if not email_ready else
                 ("No pending students." if len(pending_students) == 0 else ""),
        )
    if send_all:
        sent, failed = 0, 0
        with st.spinner(f"Sending to {len(pending_students)} student(s)…"):
            for _, row in pending_students.iterrows():
                ekey = f"{subj}|{task}|{row['Student Name']}"
                if st.session_state.email_results.get(ekey, {}).get("ok"):
                    continue  # already sent successfully this session
                ok, msg = send_reminder(
                    sender_email, app_password,
                    row["Email"], row["Student Name"], subj, task, due,
                )
                st.session_state.email_results[ekey] = {"ok": ok, "msg": msg}
                if ok:
                    sent += 1
                else:
                    failed += 1
        if sent:
            st.toast(f"Sent {sent} reminder(s) successfully!", icon="✅")
        if failed:
            st.toast(f"{failed} email(s) failed — check credentials.", icon="❌")
        st.rerun()

    st.markdown("---")

    # Table header
    h0, h1, h2, h3, h4, h5 = st.columns([.4, 2.0, 2.3, 1.3, 1.8, 1.8])
    h0.markdown("**#**")
    h1.markdown("**Student Name**")
    h2.markdown("**Email**")
    h3.markdown("**Status**")
    h4.markdown("**Send Email**")
    h5.markdown("**Change Status**")
    st.divider()

    for i, row in task_stud.iterrows():
        name         = row["Student Name"]
        email        = row["Email"]
        is_submitted = row["Submitted"] == "Yes"
        ekey         = f"{subj}|{task}|{name}"

        c0, c1, c2, c3, c4, c5 = st.columns([.4, 2.0, 2.3, 1.3, 1.8, 1.8])
        c0.markdown(f"**{i+1}**")
        c1.markdown(f"👤 {name}")
        c2.markdown(
            f"<span style='font-size:.82rem;color:#475569;'>{email}</span>",
            unsafe_allow_html=True,
        )

        with c3:
            if is_submitted:
                st.markdown('<span class="badge-ok">✅ Submitted</span>', unsafe_allow_html=True)
            else:
                st.markdown('<span class="badge-no">❌ Pending</span>', unsafe_allow_html=True)

        with c4:
            if is_submitted:
                st.markdown("<span style='color:#CBD5E1;'>—</span>", unsafe_allow_html=True)
            elif ekey in st.session_state.email_results:
                res = st.session_state.email_results[ekey]
                if res["ok"]:
                    st.markdown('<span class="sent-tag">📧 Sent!</span>', unsafe_allow_html=True)
                else:
                    st.markdown(
                        f"<span style='color:#EF4444;font-size:.78rem;'>{res['msg'][:50]}</span>",
                        unsafe_allow_html=True,
                    )
                    if st.button("Retry", key=f"retry_{ekey}"):
                        del st.session_state.email_results[ekey]
                        st.rerun()
            else:
                btn = st.button(
                    "📧 Send Reminder",
                    key=f"send_{ekey}",
                    use_container_width=True,
                    disabled=not email_ready,
                    help="Configure email credentials in the sidebar first." if not email_ready else "",
                )
                if btn:
                    with st.spinner(f"Sending to {name}…"):
                        ok, msg = send_reminder(
                            sender_email, app_password,
                            email, name, subj, task, due,
                        )
                    st.session_state.email_results[ekey] = {"ok": ok, "msg": msg}
                    if not ok:
                        st.toast(f"Failed: {msg}", icon="❌")
                    st.rerun()

        with c5:
            if is_submitted:
                if st.button("↩ Mark Pending", key=f"tog_{ekey}", use_container_width=True):
                    update_status(subj, task, name, "No")
                    st.session_state.email_results.pop(ekey, None)
                    st.rerun()
            else:
                if st.button("✓ Mark Submitted", key=f"tog_{ekey}", use_container_width=True):
                    update_status(subj, task, name, "Yes")
                    st.session_state.email_results.pop(ekey, None)
                    st.rerun()

# ── Router ────────────────────────────────────────────────────────────────────
if st.session_state.page == "main":
    page_main()
else:
    page_task()
