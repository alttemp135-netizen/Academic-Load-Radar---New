"""Academic Load Radar — run: python -m streamlit run app.py

Install the only direct dependency: python -m pip install streamlit
All data lives in this browser session. OAuth, forecasts, and cohort data are
explicit simulations; no Google account, model training, or external service is used.
"""
import hashlib
import html
import re
from datetime import date, datetime, timedelta, timezone
from uuid import uuid4

import pandas as pd
import streamlit as st

st.set_page_config(page_title="Academic Load Radar", page_icon="📡", layout="wide")
st.markdown("""<style>
:root {
 --bg:#f6faf7; --surface:#ffffff; --surface-2:#f0f7f2; --sidebar:#eaf3ed;
 --text:#1a2e26; --muted:#52665c; --border:#dce7df; --border-strong:#7b9586;
 --brand:#246c49; --brand-strong:#194e35; --on-brand:#ffffff;
 --brand-soft:#e2f1e7; --brand-soft-text:#215b3c; --ring:#278052; --glow:rgba(39,128,82,.22);
 --disabled-bg:#e4ebe6; --disabled-text:#4b5e53;
 --ok:#278052; --warn:#a66b00; --bad:#c44343;
 --font-sans:ui-sans-serif,system-ui,-apple-system,"Segoe UI",Roboto,"Helvetica Neue",Arial,sans-serif;
 --fs-xs:.78rem; --fs-sm:.875rem; --fs-lg:1.25rem;
 --fs-xl:clamp(1.5rem,1.1rem + 1.2vw,1.9rem);
 --fs-2xl:clamp(2.1rem,1.3rem + 3vw,3.4rem);
 --sp-1:4px; --sp-2:8px; --sp-3:12px; --sp-4:16px; --sp-5:24px; --sp-6:32px; --sp-7:48px;
 --r-sm:8px; --r-md:14px; --r-lg:22px; --r-pill:999px;
 --shadow-1:0 1px 2px rgba(26,46,38,.06); --shadow-2:0 8px 22px rgba(26,46,38,.12);
 --z-base:0; --z-sticky:10; --z-overlay:100;
 --ease:cubic-bezier(.2,.7,.2,1); --t-fast:120ms; --t-base:200ms;
}
@media (prefers-color-scheme: dark) {
 :root {
  --bg:#0a120c; --surface:#101a13; --surface-2:#16231a; --sidebar:#08100a;
  --text:#eaf3ec; --muted:#9db3a3; --border:#1f3326; --border-strong:#3a5a46;
  --brand:#3ddc84; --brand-strong:#7ff0ae; --on-brand:#04140a;
  --brand-soft:#123222; --brand-soft-text:#9ff0c1; --ring:#7ff0ae; --glow:rgba(61,220,132,.28);
  --disabled-bg:#16231a; --disabled-text:#86a090;
  --ok:#4fd38a; --warn:#f0b429; --bad:#ff7070;
  --shadow-1:0 1px 2px rgba(0,0,0,.5); --shadow-2:0 10px 28px rgba(0,0,0,.55);
 }
}
.stApp {background:var(--bg);color:var(--text);color-scheme:light dark;font-family:var(--font-sans)}
[data-testid="stHeader"] {background:var(--bg) !important;color:var(--text) !important;z-index:var(--z-sticky)}
[data-testid="stHeader"] button {color:var(--text) !important}
[data-testid="stHeader"] svg {fill:currentColor}
[data-testid="stMarkdownContainer"] {color:inherit}
[data-testid="stWidgetLabel"] p,[data-testid="stCheckbox"] label p,
[data-testid="stMetricLabel"],[data-testid="stMetricValue"] {color:var(--text) !important}
[data-testid="stCaptionContainer"] p {color:var(--muted) !important;line-height:1.55}
.block-container {max-width:1180px;padding-top:6rem !important;padding-bottom:var(--sp-7)}
@media (max-width:640px) {
 .block-container {padding-top:5rem !important;padding-left:var(--sp-4);padding-right:var(--sp-4)}
}
/* Type: heavy, tight sans headlines */
h1,h2,h3 {font-family:var(--font-sans);color:var(--text);letter-spacing:-.03em;font-weight:800;
 text-wrap:balance;overflow-wrap:anywhere}
h1 {font-size:var(--fs-2xl) !important;line-height:1.05;padding-bottom:var(--sp-2)}
h2,[data-testid="stHeading"] h2 {font-size:var(--fs-xl) !important;line-height:1.15}
h3 {font-size:var(--fs-lg) !important;line-height:1.25}
p,li {line-height:1.6}
[data-testid="stMarkdownContainer"] p {max-width:68ch}
[data-testid="stSidebar"] h1 {font-size:var(--fs-lg) !important;padding-bottom:0}
.muted {color:var(--muted);font-size:var(--fs-sm)}
hr {border-color:var(--border) !important}
/* Eyebrow becomes a status pill with a pulsing dot */
.eyebrow {display:inline-flex;align-items:center;gap:var(--sp-2);color:var(--muted);font-size:var(--fs-xs);
 letter-spacing:.06em;font-weight:600;margin-bottom:var(--sp-3);padding:6px 14px;max-width:100%;
 background:var(--surface);border:1px solid var(--border);border-radius:var(--r-pill)}
.eyebrow::before {content:"";flex:none;width:8px;height:8px;border-radius:50%;background:var(--brand);
 animation:pulse 2s ease-in-out infinite}
/* Genre-style marquee ticker */
.ticker {overflow:hidden;margin:var(--sp-4) 0 var(--sp-5);
 -webkit-mask-image:linear-gradient(90deg,transparent,#000 8%,#000 92%,transparent);
 mask-image:linear-gradient(90deg,transparent,#000 8%,#000 92%,transparent)}
.ticker-track {display:flex;width:max-content;animation:tick 32s linear infinite;will-change:transform}
.ticker:hover .ticker-track {animation-play-state:paused}
.ticker span {margin-right:var(--sp-2);padding:6px 16px;border:1px solid var(--border);border-radius:var(--r-pill);
 background:var(--surface);color:var(--muted);font-size:var(--fs-sm);font-weight:600;white-space:nowrap}
@keyframes tick {to {transform:translateX(-50%)}}
@keyframes pulse {0%,100% {opacity:1} 50% {opacity:.3}}
@keyframes rise {from {opacity:0;transform:translateY(10px)} to {opacity:1;transform:none}}
/* Sidebar + device-picker style navigation cards */
[data-testid="stSidebar"] {background:var(--sidebar);border-right:1px solid var(--border)}
[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] [data-testid="stCaptionContainer"] p,
[data-testid="stSidebar"] [data-testid="stMetricLabel"] *,
[data-testid="stSidebar"] [data-testid="stMetricValue"],
[data-testid="stSidebar"] [data-testid="stWidgetLabel"] p,
[data-testid="stSidebar"] [data-testid="stRadio"] label,
[data-testid="stSidebar"] [data-testid="stRadio"] label p {color:var(--text) !important}
[data-testid="stSidebar"] [data-testid="stCaptionContainer"] p {color:var(--muted) !important}
[data-testid="stRadio"] label {
 width:100%;padding:var(--sp-3) var(--sp-4);margin-bottom:6px;background:var(--surface);
 border:1px solid var(--border);border-radius:var(--r-md);
 transition:transform var(--t-fast) var(--ease),border-color var(--t-base) var(--ease),
  background-color var(--t-base) var(--ease),box-shadow var(--t-base) var(--ease);
}
[data-testid="stRadio"] label:hover {border-color:var(--border-strong);transform:translateX(2px)}
[data-testid="stRadio"] label:active {transform:scale(.98)}
[data-testid="stRadio"] label:has(input:checked) {background:var(--brand-soft);border-color:var(--brand);box-shadow:0 0 0 3px var(--glow)}
[data-testid="stRadio"] label:has(input:focus-visible) {outline:3px solid var(--ring);outline-offset:2px}
/* Inputs */
[data-testid="stTextInput"] [data-baseweb="base-input"],
[data-testid="stDateInput"] [data-baseweb="base-input"] {background:var(--surface) !important}
[data-testid="stTextInput"] [data-baseweb="input"],[data-testid="stDateInput"] [data-baseweb="input"],
[data-testid="stSelectbox"] [data-baseweb="select"] > div,
[data-testid="stMultiSelect"] [data-baseweb="select"] > div {
 background-color:var(--surface) !important;color:var(--text) !important;
 border:1px solid var(--border-strong) !important;border-radius:var(--r-md);
 transition:border-color var(--t-base) var(--ease),box-shadow var(--t-base) var(--ease);
}
[data-testid="stTextInput"] input,[data-testid="stDateInput"] input,
[data-testid="stSelectbox"] input,[data-testid="stMultiSelect"] input {
 background-color:var(--surface) !important;color:var(--text) !important;
 -webkit-text-fill-color:var(--text) !important;caret-color:var(--text);
}
[data-testid="stSelectbox"] [data-baseweb="select"] > div > div {color:var(--text) !important}
[data-testid="stMultiSelect"] [data-baseweb="tag"] {
 background-color:var(--brand-soft) !important;color:var(--brand-soft-text) !important;border-radius:var(--r-pill);
}
[data-testid="stSelectbox"] svg,[data-testid="stMultiSelect"] svg {fill:var(--text) !important}
[data-testid="stTextInput"] input::placeholder {color:var(--muted) !important;opacity:1}
[data-testid="stTextInput"] [data-baseweb="input"]:focus-within,
[data-testid="stDateInput"] [data-baseweb="input"]:focus-within,
[data-testid="stSelectbox"] [data-baseweb="select"] > div:focus-within,
[data-testid="stMultiSelect"] [data-baseweb="select"] > div:focus-within {
 outline:2px solid var(--ring);outline-offset:2px;border-color:var(--ring) !important;
 box-shadow:0 0 0 4px var(--glow);
}
/* Buttons: pill, glowing primary, lift on hover, press-in on active */
:is([data-testid="stButton"],[data-testid="stFormSubmitButton"],
    [data-testid="stFileUploader"],[data-testid="stDownloadButton"]) button {
 background:var(--surface) !important;color:var(--text) !important;
 -webkit-text-fill-color:var(--text) !important;
 border:1px solid var(--border-strong) !important;border-radius:var(--r-pill);
 font-weight:700;min-height:2.7rem;padding-inline:var(--sp-5);box-shadow:var(--shadow-1);
 transition:transform var(--t-fast) var(--ease),box-shadow var(--t-base) var(--ease),
  background-color var(--t-base) var(--ease),border-color var(--t-base) var(--ease);
}
:is([data-testid="stButton"],[data-testid="stFormSubmitButton"]) button:is([kind="primary"],[kind="primaryFormSubmit"]) {
 background:var(--brand) !important;color:var(--on-brand) !important;
 -webkit-text-fill-color:var(--on-brand) !important;border-color:var(--brand) !important;
 box-shadow:0 4px 16px var(--glow);
}
:is([data-testid="stButton"],[data-testid="stFormSubmitButton"],
    [data-testid="stFileUploader"],[data-testid="stDownloadButton"]) button:not(:disabled):hover {
 background:var(--brand-soft) !important;color:var(--text) !important;
 -webkit-text-fill-color:var(--text) !important;border-color:var(--brand) !important;
 transform:translateY(-2px);box-shadow:var(--shadow-2);
}
:is([data-testid="stButton"],[data-testid="stFormSubmitButton"]) button:is([kind="primary"],[kind="primaryFormSubmit"]):not(:disabled):hover {
 background:var(--brand-strong) !important;color:var(--on-brand) !important;
 -webkit-text-fill-color:var(--on-brand) !important;border-color:var(--brand-strong) !important;
 box-shadow:0 10px 28px var(--glow);
}
:is([data-testid="stButton"],[data-testid="stFormSubmitButton"],
    [data-testid="stFileUploader"],[data-testid="stDownloadButton"]) button:not(:disabled):active {
 transform:scale(.97);box-shadow:none;
}
:is([data-testid="stButton"],[data-testid="stFormSubmitButton"],
    [data-testid="stFileUploader"],[data-testid="stDownloadButton"]) button:focus-visible {
 outline:3px solid var(--ring) !important;outline-offset:3px;
}
:is([data-testid="stButton"],[data-testid="stFormSubmitButton"],
    [data-testid="stFileUploader"],[data-testid="stDownloadButton"]) button:disabled {
 background:var(--disabled-bg) !important;color:var(--disabled-text) !important;
 -webkit-text-fill-color:var(--disabled-text) !important;border-color:var(--border) !important;
 opacity:1 !important;box-shadow:none;cursor:not-allowed;
}
.stApp button [data-testid="stMarkdownContainer"],
.stApp button [data-testid="stMarkdownContainer"] p {color:inherit !important;-webkit-text-fill-color:inherit !important}
[data-testid="stFileUploaderDropzone"] {
 background:var(--surface) !important;color:var(--text) !important;
 border:1px dashed var(--border-strong) !important;border-radius:var(--r-lg);
}
[data-testid="stFileUploaderDropzoneInstructions"] :is(span,small,p) {color:var(--text) !important}
/* Windows: bordered containers, alerts, expanders, tables, metrics */
[data-testid="stVerticalBlockBorderWrapper"] {border-color:var(--border) !important;border-radius:var(--r-lg)}
[data-testid="stAlert"] {border-radius:var(--r-md)}
[data-testid="stExpander"] details {border-color:var(--border) !important;border-radius:var(--r-md);background:var(--surface)}
[data-testid="stDataFrame"],[data-testid="stDataEditor"] {border-radius:var(--r-md);overflow:hidden}
div[data-testid="stMetric"] {background:var(--surface);border:1px solid var(--border);
 border-radius:var(--r-md);padding:var(--sp-4);box-shadow:var(--shadow-1)}
.card,.day {background:var(--surface);color:var(--text);border:1px solid var(--border);box-shadow:var(--shadow-1);
 transition:transform var(--t-base) var(--ease),border-color var(--t-base) var(--ease),box-shadow var(--t-base) var(--ease);
 animation:rise .45s var(--ease) backwards}
.card:hover,.day:hover {transform:translateY(-2px);border-color:var(--border-strong);box-shadow:var(--shadow-2)}
.card {border-radius:var(--r-lg);padding:var(--sp-5);margin:var(--sp-2) 0 var(--sp-4);min-height:150px}
.card b {font-weight:700}
.card h3 {font-size:var(--fs-xl) !important;line-height:1;margin:var(--sp-2) 0}
.card .muted {margin:var(--sp-1) 0 0}
.card[style*="#278052"] {border-top-color:var(--ok) !important} .card h3[style*="#278052"] {color:var(--ok) !important}
.card[style*="#a66b00"] {border-top-color:var(--warn) !important} .card h3[style*="#a66b00"] {color:var(--warn) !important}
.card[style*="#c44343"] {border-top-color:var(--bad) !important} .card h3[style*="#c44343"] {color:var(--bad) !important}
.badge {display:inline-block;background:var(--brand-soft);color:var(--brand-soft-text);
 border:1px solid var(--border-strong);border-radius:var(--r-pill);padding:6px 14px;
 font-size:var(--fs-sm);font-weight:600;margin-bottom:var(--sp-3);max-width:100%;overflow-wrap:anywhere;
 animation:rise .45s var(--ease) backwards}
.day {border-radius:var(--r-md);padding:var(--sp-3);min-height:160px;margin-bottom:var(--sp-3);min-width:0;overflow-wrap:anywhere}
.day b {font-weight:700}
.event {border-left:3px solid var(--brand);padding:var(--sp-2);margin-top:var(--sp-2);
 background:var(--surface-2);border-radius:0 var(--r-sm) var(--r-sm) 0;font-size:var(--fs-sm);line-height:1.4}
.stApp,[data-testid="stMain"] {overflow-x:clip}
img,svg,canvas {max-width:100%}
@media (prefers-reduced-motion: reduce) {
 *,*::before,*::after {transition-duration:.01ms !important;animation:none !important;scroll-behavior:auto !important}
 :is([data-testid="stButton"],[data-testid="stFormSubmitButton"],
     [data-testid="stFileUploader"],[data-testid="stDownloadButton"]) button,
 .card:hover,.day:hover,[data-testid="stRadio"] label:hover {transform:none !important}
}
</style>""", unsafe_allow_html=True)

TODAY = date.today()
MONDAY = TODAY - timedelta(days=TODAY.weekday())
CATEGORIES = ["Exam", "Assignment", "Lab"]
STATUSES = ["Pending", "In Progress", "Completed"]
VIEWS = ["🏠 Onboarding & Sync", "📊 Radar Dashboard", "📅 Calendar & Timetable", "💡 Insights & Sunday Check-In"]


def task(title, due, category, weight, source="Demo", uid=None):
    return dict(id=uid or uuid4().hex, title=title, due=due.isoformat(),
                category=category, weight=weight, status="Pending", source=source)


def initialize():
    if "tasks" not in st.session_state:
        st.session_state.tasks = [
            task("Reading response", MONDAY + timedelta(days=2), "Assignment", 1),
            task("Statistics quiz", MONDAY + timedelta(days=8), "Exam", 3),
            task("Design brief", MONDAY + timedelta(days=10), "Assignment", 2),
            task("Physics lab exam", MONDAY + timedelta(days=16), "Lab", 4),
            task("Chemistry lab exam", MONDAY + timedelta(days=17), "Lab", 4),
            task("Algorithms project", MONDAY + timedelta(days=17), "Assignment", 5),
            task("Calculus midterm", MONDAY + timedelta(days=18), "Exam", 5),
            task("Research reflection", MONDAY + timedelta(days=23), "Assignment", 1),
        ]
    for key, value in dict(consent=False, google=False, imports={}, actions={}, feedback={}).items():
        if key not in st.session_state:
            st.session_state[key] = value


def read_ics(raw):
    """Import DTSTART/SUMMARY from VEVENTs; ignore all other personal fields.

    Recurrence rules are not expanded. Dates retain the calendar's written date;
    UTC timestamps use their UTC date. This prototype imports dated tasks only.
    """
    text = raw.decode("utf-8-sig")
    if "BEGIN:VCALENDAR" not in text or "END:VCALENDAR" not in text:
        raise ValueError("This file is not a complete iCalendar (.ics) calendar.")
    lines = re.sub(r"\r?\n[ \t]", "", text).splitlines()
    events, current, skipped, recurring = [], None, 0, 0
    for line in lines:
        if line.strip() == "BEGIN:VEVENT":
            current = {}
        elif line.strip() == "END:VEVENT" and current is not None:
            try:
                value = current.get("DTSTART", "")
                if not re.fullmatch(r"\d{8}(?:T\d{6}Z?)?", value):
                    raise ValueError("Invalid DTSTART")
                due = datetime.strptime(value[:8], "%Y%m%d").date()
                title = current.get("SUMMARY", "Untitled calendar event")
                title = re.sub(r"\\([nN,;\\])", lambda m: " " if m[1].lower() == "n" else m[1], title).strip()
                if current.get("STATUS") != "CANCELLED":
                    category = "Lab" if "lab" in title.lower() else "Exam" if any(w in title.lower() for w in ("exam", "quiz", "midterm")) else "Assignment"
                    uid = hashlib.sha256((current.get("UID", title) + "|" + value).encode()).hexdigest()
                    events.append(task(title or "Untitled calendar event", due, category, 3, "ICS", uid))
                    recurring += int("RRULE" in current)
            except ValueError:
                skipped += 1
            current = None
        elif current is not None and ":" in line:
            key, value = line.split(":", 1)
            current[key.split(";", 1)[0].upper()] = value
    return events, skipped, recurring


def onboarding():
    st.markdown('<div class="eyebrow">PLAN WITH A LITTLE MORE BREATHING ROOM</div>', unsafe_allow_html=True)
    st.title("Know the crunch before it hits")
    st.write("Bring your deadlines together. Spot busy weeks early and make room for rest.")
    chips = "".join(f"<span>{html.escape(w)}</span>" for w in (CATEGORIES + STATUSES) * 2)
    st.markdown(f'<div class="ticker" aria-hidden="true"><div class="ticker-track">{chips}{chips}</div></div>', unsafe_allow_html=True)
    with st.container(border=True):
        st.subheader("Your calendar, your choice")
        st.caption("Privacy & consent · DPDP-oriented prototype")
        consent = st.checkbox("Opt-in: We only read calendar dates and event titles, never messages or location data.", key="consent")
        st.caption("Optional import. Only dates and titles are retained from calendar events; other fields are discarded. Session data is not written to a database. This demo is not a legal compliance certification.")
        if consent:
            st.success("Consent recorded. Calendar connection and file import are enabled.")
        else:
            st.info("Manual entry is available without calendar access. Revoking consent disables further imports; use Clear imported data to remove existing imports.")
        a, b = st.columns(2)
        with a:
            if st.button("Connect Google Calendar (OAuth Mock)", disabled=not consent, use_container_width=True):
                st.session_state.google = True
                st.success("Mock Google Calendar connected. No account access or network sync occurred.")
            if st.session_state.google:
                st.caption("Google Calendar: mock connection active")
        with b:
            upload = st.file_uploader("Upload .ics Calendar File", type=["ics"], disabled=not consent, key="ics_upload")
            if upload is not None and consent:
                raw = upload.getvalue()
                digest = hashlib.sha256(raw).hexdigest()
                if digest not in st.session_state.imports:
                    try:
                        if len(raw) > 5_000_000:
                            raise ValueError("Please choose a calendar smaller than 5 MB.")
                        events, skipped, recurring = read_ics(raw)
                        existing = {t["id"] for t in st.session_state.tasks}
                        added = 0
                        for event in events:
                            if event["id"] not in existing:
                                st.session_state.tasks.append(event)
                                existing.add(event["id"])
                                added += 1
                        st.session_state.imports[digest] = (added, skipped, recurring)
                    except (ValueError, UnicodeError) as exc:
                        st.error(str(exc))
                if digest in st.session_state.imports:
                    added, skipped, recurring = st.session_state.imports[digest]
                    st.success(f"File processed: {added} new task(s) imported; {skipped} invalid or undated event(s) skipped.")
                    if recurring:
                        st.info(f"{recurring} recurring event(s): only the initial occurrence was imported.")
            st.caption("Imports use DTSTART; recurring series are not expanded. Re-uploading does not duplicate tasks.")
        if st.button("Clear imported data"):
            st.session_state.tasks = [t for t in st.session_state.tasks if t["source"] != "ICS"]
            st.session_state.imports = {}
            st.session_state.google = False
            st.session_state.pop("ics_upload", None)
            st.rerun()
    st.subheader("Add a deadline yourself")
    with st.form("manual_task", clear_on_submit=True):
        title = st.text_input("Task Name", max_chars=150)
        a, b, c = st.columns(3)
        due = a.date_input("Due Date", TODAY)
        category = b.selectbox("Category", CATEGORIES)
        weight = c.slider("Credits (1–4)", 1, 4, 3)
        if st.form_submit_button("Add task", type="primary"):
            if title.strip():
                st.session_state.tasks.append(task(title.strip(), due, category, weight, "Manual"))
                st.success(f"Added {title.strip()} for {due:%d %b %Y}.")
            else:
                st.error("Enter a task name before adding the deadline.")


def dashboard():
    st.title("Your academic load radar")
    st.write("Four weeks ahead, with time to adjust.")
    st.caption("Illustrative workload score = pending credit weight ÷ 23 × 100, capped at 100. Light < 30; moderate < 65; high ≥ 65. Scores are planning indicators, not calibrated probabilities.")
    weeks = []
    for i, col in enumerate(st.columns(4)):
        start = MONDAY + timedelta(weeks=i)
        tasks = [t for t in st.session_state.tasks if start <= date.fromisoformat(t["due"]) < start + timedelta(days=7) and t["status"] != "Completed"]
        score = min(100, round(sum(t["weight"] for t in tasks) / 23 * 100))
        label, color = ("Light Load", "#278052") if score < 30 else ("Moderate Load", "#a66b00") if score < 65 else ("High-Risk Overload", "#c44343")
        with col:
            st.markdown(f'<div class="card" style="border-top:5px solid {color}"><b>Week {i+1}</b><p class="muted">{start:%d %b} – {start + timedelta(days=6):%d %b}</p><h3 style="color:{color}">{score}%</h3><b>{label}</b></div>', unsafe_allow_html=True)
            st.progress(score / 100)
        weeks.append((tasks, score))
    st.caption("The initial sample shows Light → Moderate → 78% High-Risk → Light. Adding tasks or completing work updates the forecast.")
    third, score = weeks[2]
    with st.container(border=True):
        st.subheader("Why Week 3 is High Risk" if score >= 65 else "What drives Week 3's load")
        thufri = sum(date.fromisoformat(t["due"]).weekday() in (3, 4) and t["weight"] >= 4 for t in third)
        labs = sorted({date.fromisoformat(t["due"]) for t in third if t["category"] == "Lab"})
        consecutive = any((b-a).days == 1 for a, b in zip(labs, labs[1:]))
        st.write(f"• {thufri} major deadlines on Thursday/Friday")
        st.write("• Back-to-back lab exams" if consecutive else "• No back-to-back lab dates currently detected")
        st.caption("Explainable rule-based factors from your tasks. This prototype does not compute SHAP values or run a trained model.")
    with st.container(border=True):
        st.subheader("Alert Sent 7 Days Ahead: Week 3 Looks Heavy" if score >= 65 else "Week 3: keep your workload balanced")
        st.caption("Simulated seven-day alert preview. Actions below are saved as plans in this session; no messages or calendar invitations are sent.")
        for col, action in zip(st.columns(3), ["Start lab record early", "Ask mentor about quiz shift", "Protect Saturday for rest"]):
            if col.button(action, use_container_width=True):
                start = MONDAY + timedelta(days=7)
                planned = start + timedelta(days=5 if "Saturday" in action else 0)
                st.session_state.actions[action] = planned.isoformat()
                st.toast(f"Plan scheduled: {action} · {planned:%d %b}", icon="✅")
        for action, due in st.session_state.actions.items():
            st.success(f"{action} — planned for {date.fromisoformat(due):%a, %d %b}")


def calendar():
    st.title("Calendar & timetable")
    if st.session_state.google and st.session_state.imports:
        badge = "Synced via Google Calendar (.ics active) · OAuth mock"
    elif st.session_state.imports:
        badge = ".ics import active · local session"
    elif st.session_state.google:
        badge = "Google Calendar mock connected · demo schedule"
    else:
        badge = "Demo & manual schedule · connect or import to add your calendar"
    st.markdown(f'<div class="badge">{badge}</div>', unsafe_allow_html=True)
    a, b = st.columns([2, 1])
    labels = {"Exams": "Exam", "Assignments": "Assignment", "Lab Reports": "Lab"}
    selected = a.multiselect("Categories", list(labels), default=list(labels))
    anchor = b.date_input("Week containing", TODAY)
    start = anchor - timedelta(days=anchor.weekday())
    filtered = sorted([t for t in st.session_state.tasks if t["category"] in [labels[x] for x in selected]], key=lambda t: t["due"])
    st.subheader(f"{start:%d %b} – {start + timedelta(days=6):%d %b %Y}")
    for i, col in enumerate(st.columns(7)):
        day = start + timedelta(days=i)
        events = [t for t in filtered if t["due"] == day.isoformat()]
        content = "".join(f'<div class="event">{html.escape(t["title"])}<br><span class="muted">{t["category"]} · {t["weight"]}/5 · {t["status"]}</span></div>' for t in events) or '<p class="muted">Room to breathe</p>'
        col.markdown(f'<div class="day"><b>{day:%a}</b><br>{day:%d %b}{content}</div>',unsafe_allow_html=True)
    st.subheader("All upcoming & recorded tasks")
    st.caption("Edit Status directly in the table. Filters apply to the grid and table; the table includes every date.")
    if not filtered:
        st.info("No tasks match these categories.")
        return
    frame = pd.DataFrame([{"ID": t["id"], "Date": date.fromisoformat(t["due"]), "Task Title": t["title"], "Category": t["category"], "Credits (1–4)": t["weight"], "Status": t["status"]} for t in filtered]).set_index("ID")
    with st.form("statuses"):
        edited = st.data_editor(frame, hide_index=True, use_container_width=True,
            disabled=["Date", "Task Title", "Category", "Credits (1–4)"],
            column_config={"Status": st.column_config.SelectboxColumn("Status", options=STATUSES, required=True)}, key="task_editor")
        if st.form_submit_button("Save task statuses", type="primary"):
            for t in st.session_state.tasks:
                if t["id"] in edited.index:
                    t["status"] = edited.loc[t["id"], "Status"]
            st.success("Task statuses saved. Your forecast has been updated.")


def insights():
    st.title("Insights & Sunday check-in")
    st.subheader("Anonymized class heat map")
    st.caption("Synthetic group data · 12 students per cohort · no individual records. Real cohort reporting would require consent and suppression of groups smaller than 10; a group threshold alone does not establish legal compliance.")
    groups = st.multiselect("Cohorts", ["Month 1", "Month 2", "Month 3"], default=["Month 1", "Month 2", "Month 3"])
    rows = []
    for g, values in zip(["Month 1", "Month 2", "Month 3"], [[22, 48, 78, 25], [30, 56, 85, 38], [18, 42, 67, 23]]):
        if g in groups:
            rows.extend({"Cohort": g, "Week": f"Week {i+1}", "Load": value, "Students": 12} for i, value in enumerate(values))
    if rows:
        st.vega_lite_chart(pd.DataFrame(rows), {"mark": {"type": "rect", "cornerRadius": 6}, "encoding": {
            "x": {"field": "Week", "type": "ordinal", "axis": {"labelAngle": 0}},
            "y": {"field": "Cohort", "type": "ordinal"},
            "color": {"field": "Load", "type": "quantitative", "scale": {"domain": [0, 50, 100], "range": ["#b7e2c4", "#f1cd70", "#ce5252"]}, "title": "Load index"},
            "tooltip": [{"field": "Cohort"}, {"field": "Week"}, {"field": "Load"}, {"field": "Students"}]}, "height": 200}, use_container_width=True)
    else:
        st.info("Select a cohort to view its trend.")
    st.divider()
    st.subheader("Sunday Check-In (Takes 10 seconds)")
    st.write("How did this past week actually feel?")
    past_week = MONDAY - timedelta(days=7)
    st.caption(f"Reflecting on {past_week:%d %b} – {past_week + timedelta(days=6):%d %b}. Available any day; one editable response per week.")
    key = past_week.isoformat()
    for col, label in zip(st.columns(3), ["Light 🟢", "OK 🟡", "Heavy 🔴"]):
        if col.button(label, use_container_width=True, type="primary" if st.session_state.feedback.get(key, {}).get("label") == label else "secondary"):
            st.session_state.feedback[key] = {"label": label, "updated_at": datetime.now(timezone.utc).isoformat()}
            st.rerun()
    if key in st.session_state.feedback:
        st.success(f"Check-in saved: {st.session_state.feedback[key]['label']}. You can update it above.")
    st.caption("Feedback is stored in session state as a simulated ground-truth label for future Phase 2 Logistic Regression / XGBoost retraining. No model is trained and no feedback is sent externally.")
    if st.session_state.feedback:
        with st.expander("Your check-in history"):
            st.dataframe(pd.DataFrame([{"Week starting": k, "Feeling": v["label"], "Updated (UTC)": v["updated_at"]} for k, v in sorted(st.session_state.feedback.items())]), hide_index=True, use_container_width=True)


initialize()
with st.sidebar:
    st.title("📡 Academic Load Radar")
    st.caption("Less last-minute. More headspace.")
    view = st.radio("Navigate", VIEWS, key="navigation")
    st.divider()
    st.metric("Open tasks", sum(t["status"] != "Completed" for t in st.session_state.tasks))
    st.caption("Interactive prototype · session-only storage. A fresh server session resets your data. Sample deadlines are relative to this week's Monday.")
    st.caption("Calendar imports retain dates and titles. Weight, category, and status are local planning fields.")

{VIEWS[0]: onboarding, VIEWS[1]: dashboard, VIEWS[2]: calendar, VIEWS[3]: insights}[view]()
