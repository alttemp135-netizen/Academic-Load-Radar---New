# Academic Load Radar

An interactive Streamlit prototype for forecasting four-week academic workload, spotting deadline crunches early, and logging weekly check-ins. All data stays in the active browser/session state—there is no database, external sync, OAuth backend, or trained ML model.

## Quick Start

1. Install dependencies:
   ```bash
   python -m pip install streamlit pandas
   ```
2. Run the app:
   ```bash
   python -m streamlit run app.py
   ```

## Deploying Without a Laptop (GitHub + Streamlit Community Cloud)

1. Put your final single-file Python script in a GitHub repository as `app.py` (or select its exact filename under **Main file path**).
2. Add a `requirements.txt` file in the repo root with:
   ```text
   streamlit
   pandas
   ```
3. Connect the repository on Streamlit Community Cloud and deploy.

## What's Inside

- **Onboarding & Sync:** Opt-in consent toggle, mock Google Calendar connection, `.ics` calendar file import (reads `DTSTART` and `SUMMARY` from `VEVENT` entries, skips invalid/cancelled events, does not expand recurrence rules, 5 MB limit), import reset, and a manual deadline form.
- **Radar Dashboard:** Four-week workload cards with color-coded risk bands (`Light Load` < 30%, `Moderate Load` < 65%, `High-Risk Overload` ≥ 65%), rule-based Week 3 risk drivers (Thursday/Friday heavy deadlines and consecutive lab dates), and simulated 7-day alert action plans.
- **Calendar & Timetable:** Category filters, weekly 7-day grid, and an editable task status table (`Pending`, `In Progress`, `Completed`) that updates the forecast.
- **Insights & Sunday Check-In:** Synthetic cohort heat map (`Month 1`, `Month 2`, `Month 3`), weekly feeling check-in (`Light 🟢`, `OK 🟡`, `Heavy 🔴`), and a session check-in history table.

## Key Changes From the Original Split Prototype

Compared to the earlier split `app.py` + `theme.py` setup (without `apply_theme()`):

- **Single-file architecture:** Theme tokens and CSS are inlined directly into the app instead of imported from a separate `theme.py` module.
- **Visual & motion refresh:** Heavy tight sans headings, pulsing status-pill eyebrow, marquee chip ticker on onboarding, device-card sidebar radio items, glowing primary pill buttons, hover lift/press states, card/day rise animations, dark/light theme tokens, and `prefers-reduced-motion` fallbacks.
- **Credits scale & labels:** Manual task slider and timetable column updated from weightage/1–5 wording to **Credits (1–4)**.
- **Cohort naming:** Insights heat map cohorts updated from `Year 1`–`Year 3` to **Month 1`–`Month 3`**.

## Limitations & Privacy Notes

- **Session-only storage:** Refreshing or restarting the server session resets tasks, imports, scheduled actions, and check-ins.
- **Simulated signals:** Workload scores, alerts, OAuth connections, and cohort heat maps are illustrative prototypes—not calibrated probabilities, SHAP explanations, or legal/DPDP compliance certifications.