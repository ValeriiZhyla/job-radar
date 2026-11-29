# Job Radar

**Job Radar** is a self-hosted job-search workspace built to save you from manually sifting through hundreds of repetitive postings. It collects vacancies via [freehire](https://github.com/strelov1/freehire), screens and summarizes them against your CV and personal criteria using your own OpenRouter API key (**BYOK** with hard USD limits), and organizes matches into a private inbox and application tracker. You can try the hosted instance at [jobs.valeriizhyla.com](https://jobs.valeriizhyla.com) or deploy your own in minutes with Docker Compose.

## How it works

```mermaid
flowchart TD
    subgraph setup ["1. Your profile (private)"]
        direction TB
        CV["CV & preferences<br/>Target role, locations & salary"]
        Search["Search & evaluation setup<br/>Queries, criteria & weights"]
        CV --> Search
    end

    subgraph pipeline ["2. AI pipeline (OpenRouter · BYOK)"]
        direction TB
        Collect["Collect postings<br/>freehire API"]
        Screen["Preliminary AI screening<br/>Jev"]
        Verify["AI verification & summarization<br/>Luna · cited evidence & fit brief"]
        Rank["Local ranking & triage"]
        Collect --> Screen --> Verify --> Rank
    end

    subgraph act ["3. Your workspace"]
        direction TB
        Inbox["Triaged inbox<br/>Match · Needs review · Mismatch"]
        Track["Plan & track applications"]
        Notify["Match notifications<br/>Email · Telegram bot"]
        Inbox --> Track
        Inbox -.-> Notify
    end

    setup --> pipeline --> act
```

## Deployment

Job Radar runs as three unprivileged Docker containers (`web`, `worker`, and a networkless `cv-parser` sandbox) backed by SQLite.

```bash
cp .env.example .env
mkdir -p data
docker compose up --build -d
docker compose exec web job-radar create-user you@example.com --admin
```

Open `http://localhost:8805`, sign in, and add your own OpenRouter API key (and optional Telegram bot) under **Connectors**—personal keys are encrypted per account and never go in `.env`.

- **Configuration & `.env` reference**: [Installation & configuration](docs/installation.md) (including `JOB_RADAR_REQUIRE_ADMIN_APPROVAL`, optional Google sign-in, SMTP, and health alerts)
- **Public HTTPS, backups & production releases**: [Deployment](docs/deployment.md) and [Operations](docs/operations.md)

## Features & guides

- **Personal workspace**: editable search presets or AI-suggested queries, daily overview, and full run history — [Your workspace](docs/personal-workspace.md)
- **Scheduling**: optional automated runs every few hours or days — [Pipeline scheduling](docs/scheduling.md)
- **Notifications & Telegram bot**: optional email or Telegram digests (**Connectors → Notifications**) and private bot commands — [Telegram commands](docs/telegram-commands.md)
- **Application tracking & notes**: manual stages, outcomes, funnel, and private company/position notes (never sent to AI; Job Radar never auto-applies) — [Applications](docs/applications.md), [Company notes](docs/company-library.md)
- **More docs**: [Dashboard setup](docs/dashboard.md), [CLI usage](docs/usage.md), [System health & alerts](docs/observability-setup.md), [Development credentials](docs/development-credentials.md), and [AGENTS.md](AGENTS.md)
