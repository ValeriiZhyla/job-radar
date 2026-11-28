# Installation & configuration

Self-host Job Radar with Docker Compose in a few minutes.

## Prerequisites

- Docker and Docker Compose (`docker compose version`)
- Optional: a reverse proxy with HTTPS (for public deployments), an SMTP account (for email verification, password reset, and digests), and Google OAuth credentials (for Google sign-in)

## Quick start

1. **Copy the example environment file:**

   ```bash
   cp .env.example .env
   chmod 600 .env
   ```

2. **Edit `.env`** for your host and preferences (see the table below). For local/private use on `http://localhost:8805`, the defaults in `.env.example` work out of the box.

3. **Create the data directory and start the stack:**

   ```bash
   mkdir -p data
   docker compose up --build -d
   ```

   This starts three containers: `web` (loopback port `127.0.0.1:8805`), `worker` (private background runner + mail sender), and `cv-parser` (networkless CV sandbox).

4. **Create the first administrator account:**

   ```bash
   docker compose exec web job-radar create-user you@example.com --admin
   ```

   Open `http://localhost:8805`, sign in, and configure your profile, searches, and credentials.

## Environment variables (`.env`)

| Variable | Default | Purpose |
| --- | --- | --- |
| `JOB_RADAR_UID` / `JOB_RADAR_GID` | `1002` | Host UID/GID that owns `data/` (SQLite DB and `master.key`). |
| `JOB_RADAR_ALLOWED_HOSTS` | `localhost,127.0.0.1` | Comma-separated allowed `Host` headers. Add your domain for public HTTPS. |
| `JOB_RADAR_PUBLIC_ORIGIN` | *(blank)* | Public base URL (e.g. `https://jobs.example.com`) used in emails and OAuth callbacks. |
| `JOB_RADAR_SECURE_COOKIES` | `false` | Set `true` behind HTTPS. |
| `JOB_RADAR_TRUSTED_PROXIES` | *(blank)* | Reverse-proxy CIDR(s) allowed to supply forwarded headers. |
| `JOB_RADAR_REQUIRE_ADMIN_APPROVAL` | `true` | Default signup policy (`true` = new accounts wait for admin approval; `false` = auto-approve after email verification). Can be changed live under **Administration → Account access**. |
| `GOOGLE_CLIENT_ID` / `GOOGLE_CLIENT_SECRET` | *(blank)* | Optional Google sign-in (`openid email`). Leave blank to hide Google sign-in. |
| `SMTP_HOST`, `SMTP_PORT`, `SMTP_USERNAME`, `SMTP_PASSWORD`, `SMTP_FROM` | *(blank / 587)* | Optional operator SMTP for verification, approval, recovery, digests, and alerts (passed only to `worker`). |
| `ADMIN_ALERT_EMAIL` | *(blank)* | Optional email address for operator health alerts. |
| `ADMIN_HEALTH_DIGEST_UTC_HOUR` | *(blank)* | Optional UTC hour (`0`–`23`) for a daily health summary email. |
| `FREEHIRE_API_TOKEN` | *(blank)* | Optional CLI/collection token; public reads require no key. |

> **Per-user credentials never go in `.env`.** Each user saves their own encrypted OpenRouter API key and optional Telegram bot token inside the dashboard under **Connectors**.

## Next steps

- **Public HTTPS & automated releases**: see [deployment.md](deployment.md)
- **Backups, diagnostics & recovery**: see [operations.md](operations.md)
- **Google sign-in setup**: see [google-sign-in.md](google-sign-in.md)
- **Observability & health alerts**: see [observability-setup.md](observability-setup.md)
