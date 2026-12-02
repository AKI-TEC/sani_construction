# Smart Expense & Labour Management System

A simple, fast, mobile-first system for logging daily business expenses. The first release deliberately puts the **Add Expense** action first: choose a type, enter only the details that apply, and save.

## Phase 1 modules

Expense is fully implemented. Labour, Sales, Projects, Accounting, Attendance, and Settings have polished placeholder routes ready for future work. Minimal Labour and Project records are available now so Labour Advance and Labour Tiffin entries use real relational references.

## Expense categories

Office Tiffin; Material Purchase; Labour Advance; Home Expense; Credit Sale; Business Expense; Donation; Tools / Assets Purchase; Labour Tiffin and Lunch; and Personal Expense. The single dynamic form shows only the fields required for the selected category. Credit Sale is stored separately and never contributes to expense totals.

## Stack

Python/Flask, SQLAlchemy, Flask-Login, Flask-WTF CSRF protection, Flask-Migrate, PostgreSQL with psycopg, and responsive HTML/CSS/vanilla JavaScript. Amounts are stored as `NUMERIC(14,2)` on PostgreSQL — never floats.

## Run locally

1. Install Python 3.10+ and PostgreSQL.
2. Create a PostgreSQL database and user, then copy `.env.example` to `.env` and set `DATABASE_URL`.
3. Create and activate a virtual environment:

   ```bash
   python -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```

4. Create the schema and fixed category data:

   ```bash
   flask --app run.py init-db
   flask --app run.py create-admin
   flask --app run.py seed-reference-data
   ```

5. Start the app:

   ```bash
   flask --app run.py run --debug
   ```

Open `http://127.0.0.1:5000`, sign in, open **Expense**, and add a transaction. The expense module opens directly to the entry screen; use the receipt icon or bottom History tab to review saved records.

## Database migrations

For a tracked production migration history, initialize Flask-Migrate after configuring PostgreSQL:

```bash
flask --app run.py db init
flask --app run.py db migrate -m "initial schema"
flask --app run.py db upgrade
```

`init-db` remains convenient for local development. For deployment use a production WSGI server, HTTPS, secure environment variables, and `flask db upgrade` rather than `init-db`.

## Labour Management Module

Labour is fully implemented. Register team members from **Labour → Add labour** with a name, Daily or Monthly wages type, and a positive INR wage. Employee IDs are assigned by the backend in the permanent `JS00001` format; PostgreSQL uses a sequence so concurrent registrations cannot duplicate an ID. Daily wages represent a daily rate; monthly wages are stored as the fixed monthly amount and are not multiplied by attendance days.

The Labour list supports search by ID or name and uses touch-friendly cards on mobile. On larger screens each record is still a single clickable record rather than a row with action buttons. A detail page provides Edit Labour and preserves the employee ID. `flask --app run.py seed-labours` idempotently creates Sofiullah (JS00001, Monthly ₹25,000), Imran (JS00002, Daily ₹450), and Hasibul (JS00003, Daily ₹500). Labour Advance uses these same Labour records as relational references.

## Global UI/UX Standards

Data records never have an Actions column. Each table row or mobile record card is keyboard-accessible and opens its detail page; editing and other actions belong on that detail page.

All screens must be mobile-first and fit the available viewport width at every supported screen size without horizontal page scrolling, clipped text, hidden values, overlapping controls, or off-screen content. Forms, tables, cards, navigation, buttons, document previews, and calendar grids must reflow responsively, remain readable, and provide touch-friendly controls. Fixed-format invoices, quotations, and other printable documents may preserve their print dimensions, but their on-screen previews must scale proportionally to the container so the complete page width is always visible; `overflow: hidden` must never be used to conceal layout defects. Desktop defaults must use a compact density: avoid oversized headings, cards, hero sections, and whitespace. Overview and navigation screens must keep their primary controls visible within a common laptop viewport without requiring vertical scrolling; lengthy detail and record screens must use pagination or intentional scrolling rather than shrink content below readable sizes.

Before handing off any UI change, verify its rendered design at both a common mobile viewport and a desktop viewport, in both light and dark modes. Check layout grouping, field alignment, overflow, button styling, hover and keyboard-focus states, contrast, input states, empty states, and pagination where record lists can exceed one page; do not rely only on route or template tests.

Filter controls should apply immediately when a user changes a dropdown, search, or amount field. A separate apply action is reserved for a custom date range, so users can set both boundary dates before querying.

## Attendance Management Module

Attendance follows a calendar-first flow: select a date, choose a running project, then record each active employee's work time. The idempotent `flask --app run.py seed-projects` command supplies Project Alpha, Project Beta, Project Gamma, and Other Work. A project is mandatory for every saved attendance record.

Single Day is the default mode; Date Range supports up to 31 days and keeps per-day selections while switching dates. The attendance entry has exactly three columns: Employee Name, Work Time, and calculated Rate. Work Time defaults to Absent and supports Full Day, Half Day, Double Day, One and Half Day, and the specified hourly options. Daily wages use an 8-hour equivalent. Monthly wages use a provisional daily equivalent of monthly wage divided by the number of calendar days in the selected month; this is attendance cost estimation, not payroll.

Each attendance save records a wage snapshot, multiplier, calculated amount, project, employee, date, and creator. The unique labour/project/date constraint updates an existing record instead of creating a duplicate. Live totals show employees, present, absent, and estimated cost. Attendance records do not automatically create Expense records.

## Company Settings & Global Configuration

Settings is the single source of truth for company identity, address/contact information, country and currency preferences, regional formats, GST/tax details, bank account details, and future quotation/invoice configuration. Only administrators may change it. The app seeds an editable development-only JS Enterprise Indian demo profile through `flask --app run.py seed-company`; it never overwrites an existing profile.

Company configuration is stored in related PostgreSQL tables for the active company, its address, tax, financial, bank, and document settings. The reusable settings service provides active-company lookup, currency formatting, and document-ready address formatting. Currency changes are configuration changes only and never silently rewrite historical transaction values. The GSTIN seed value is illustrative demo data only and not a verified registration.

## Project location fields

Projects use the Company Settings country to provide a locally cached, searchable subdivision list. India includes all 28 states and 8 union territories with ISO subdivision codes. **Project Location = State + Area**: both are required for new projects, and Area is a free-text village, town, locality, or neighbourhood field (up to 150 characters). The app dynamically formats locations as `Area, State`; no separate Location input exists. New projects snapshot country, state, and area, preserving historical project locations if the company country later changes.

## Development status

- Authentication — Implemented
- Main Dashboard — Implemented
- Expense Module — Implemented
- Labour Module — Implemented
- Attendance — Implemented
- Company Settings — Implemented
- Sales, Projects, Accounting, Settings — Coming Soon

## Deploy to Railway

This project includes `railway.json`, which starts Gunicorn, applies migrations before each deployment, seeds the fixed expense categories, and exposes `/health` for Railway's deployment health check.

1. Push this repository, then create a Railway service from it.
2. In the service **Variables**, add `DATABASE_URL` using a Railway variable reference to your PostgreSQL service (recommended) or add the hosted PostgreSQL URL there. Do not commit it to Git.
3. Add a strong random `SECRET_KEY` and set `COOKIE_SECURE=true`.
4. Railway reads `railway.json`; the deployment runs migrations first, then starts Gunicorn on Railway's assigned port.
5. Once deployed, use the Railway shell to create the first administrator:

   ```bash
   flask --app run.py create-admin
   ```

For local PostgreSQL, copy `.env.example` to `.env`, replace its `DATABASE_URL` with your local connection URL, set `COOKIE_SECURE=false`, and use `flask --app run.py db upgrade` followed by `flask --app run.py seed-categories`.

## Tests

```bash
pytest
```

Tests cover login protection, a successful dynamic expense save, and positive amount validation. Expand this suite as Labour and Projects gain management screens.
JS Enterprise Expense Management
