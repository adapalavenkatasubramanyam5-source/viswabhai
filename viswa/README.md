# BloodBridge

Local-first Flask starter for coordinating donor profiles, recipient requests, staff review, and blood inventory. This is a software prototype, not a clinical system; licensed blood bank staff must confirm availability, compatibility, eligibility, and every clinical decision.

## 1. Local setup

From this folder, create and activate a virtual environment, install dependencies, copy `.env.example` to `.env`, replace `SECRET_KEY` with a random secret, then run:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
python app.py
```

Open http://127.0.0.1:5000. On macOS/Linux use `source .venv/bin/activate`. SQLite is created under Flask's instance directory. Set `FLASK_DEBUG=1` only during local development.

## 2. Try the workflows

1. Register as donor with blood group and city; sign in and set availability and emergency opt-in.
2. Register a second account as recipient; submit a request and mark urgency if needed.
3. Register as staff; staff can review requests, change inventory by signed unit deltas, and download the inventory CSV.
4. Test mobile layout via browser responsive mode and use the top-right theme control.

Administrator creation is deliberately not exposed to public registration. Provision the first administrator through a controlled operator process before deployment. Do not promote users by editing production data casually.

## 3. Current feature boundaries

- Passwords are hashed; sessions are HTTP-only and same-site; Flask-WTF CSRF protection is enabled. Use HTTPS and `COOKIE_SECURE=1` in production.
- The local demo marks accounts verified at signup. It does not perform identity or email verification. Add a verified email provider and short-lived, single-use verification tokens before real use.
- Forgot-password currently returns a generic response only. It does not reset credentials. Implement expiring, single-use tokens and email delivery before enabling real accounts.
- Emergency opt-in and eligibility flags are stored, but the app intentionally does not send donor notifications. Add an audited notification provider and clinician-approved eligibility policy before enabling alerts. Never contact a donor without explicit opt-in and current eligibility confirmation.
- Donation appointments, expiry tracking, components beyond whole blood, stock issue/receipt reconciliation, and analytics charts need their operational workflow and validation before production. Avoid treating inventory values as clinically confirmed availability.
- Add rate limiting, login lockout, account verification, security headers, backups, data retention rules, privacy notice/consent, audit review, and monitoring before handling real health-related data.

## 4. DynamoDB and IAM

Local development uses SQLite. The DynamoDB adapter is not yet implemented; setting `DATABASE_BACKEND=dynamodb` fails closed rather than silently using another store. For AWS integration:

1. Define and review access patterns before choosing keys. A reasonable starting design uses separate Users, Donors, Requests, Inventory, Appointments, and Audit tables, each with documented partition/sort keys and indexes for city/group/status queries.
2. Implement a repository interface matching `services/store.py`, using boto3 `Table` operations with condition expressions for inventory changes and state transitions. Add pagination and idempotency keys. Never interpolate user input into expressions.
3. Provision tables with encryption at rest, point-in-time recovery, backups, and least-privilege IAM. Attach an EC2 instance profile; grant only required table actions and exact table ARNs. Do not put AWS keys in `.env` or source.
4. Add migration/seed tooling and test against a dedicated AWS test account before switching production. Set the region and table names from environment configuration.

## 5. EC2 / Gunicorn / Nginx

Install Python, Nginx, and a certificate management solution on a hardened EC2 instance in a private application subnet where possible. Attach an instance role and restrict inbound security group traffic to HTTPS (and limited administrative access). Deploy with a non-root service account and a protected environment file outside the repository.

Example Gunicorn command:

```bash
gunicorn --workers 3 --bind 127.0.0.1:8000 app:app
```

Configure Nginx to proxy to `127.0.0.1:8000`, preserve `Host` and forwarded scheme headers, set request size/time limits, and redirect HTTP to HTTPS. Use a managed TLS certificate, enable secure cookies, keep secrets out of logs, and run Gunicorn under systemd. The exact Nginx, certificate, IAM, and systemd configuration depends on the chosen domain, OS image, and deployment model; review before applying.

## 6. Project map

- `app.py`, `config.py`: application factory and environment configuration
- `routes/`: authentication and workflows
- `services/`: storage and authorization helpers
- `templates/`, `static/`: responsive frontend
- `deploy/`: deployment configuration location
- `tests/`: reserved for automated coverage

## 7. Common issues

- Missing module: activate the virtual environment and rerun `pip install -r requirements.txt`.
- CSRF error: submit forms through the rendered pages; every POST form needs its CSRF token.
- Database locked: stop duplicate development servers and retry; SQLite is for local/small-scale development only.
- Donor form fields: choose Blood donor to reveal blood group and city fields.
- Production secret: replace `SECRET_KEY`, set `COOKIE_SECURE=1`, disable debug, and terminate existing sessions after rotation.

## Add the complete donation video

Place the finished 5-minute MP4 at static/videos/blood-donation-process.mp4. The homepage player uses this local file and requires no external streaming host. The MP4 must be supplied separately; the ZIP includes a note in that folder. Open the homepage and press Play to start video with sound. The browser player supports subtitles when a WebVTT subtitle file is added using a <track> element.

