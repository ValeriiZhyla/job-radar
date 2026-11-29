# Job Radar

Open the [dashboard](https://jobs.valeriizhyla.com). Sign up and wait for admin approval—we’ll email you when your account is ready. Bring your own OpenRouter key; Telegram is optional. Development runs separately; reviewed PRs merged into `main` deploy automatically. See [deployment](docs/deployment.md) for setup and recovery.

Find engineering opportunities, understand the fit and keep a personal shortlist. Job Radar combines freehire collection, configurable AI evaluation through OpenRouter and optional email/Telegram digests in a dashboard with separate user accounts.

## How it works

```mermaid
---
config:
  layout: elk
  flowchart:
    curve: linear
    nodeSpacing: 40
    rankSpacing: 45
---
flowchart TD
    subgraph setup ["1. Your profile (private)"]
        direction TB
        CV["CV + Preferences<br/>Target role, locations & criteria"]
        Search["Search queries<br/>Presets, AI-suggested or manual"]
        CV --> Search
    end

    subgraph pipeline ["2. Budgeted pipeline (BYOK · USD caps)"]
        direction TB
        Collect["Collect postings<br/>freehire API · recency queue"]
        Screen["Preliminary AI Screening<br/>Jev · cached"]
        Verify["AI Verification & Summarization<br/>Luna · cited evidence & fit brief"]
        Rank["Local Ranking & Triage<br/>Deterministic weights & salary math"]
        Collect --> Screen --> Verify --> Rank
    end

    subgraph act ["3. Your workspace"]
        direction TB
        Inbox["Triaged Inbox<br/>AI match · Needs review · Mismatch"]
        Track["Plan and Track Applications"]
        Notify["Match Notifications<br/>Email · Telegram bot"]
        Inbox --> Track
        Inbox -.-> Notify
    end

    CV -.-> Screen
    CV -.-> Verify
    Search --> Collect
    Rank --> Inbox
```

## Get started

Follow the brief [installation & configuration guide](docs/installation.md) (uses [`.env.example`](.env.example)), or start locally with Docker Compose:

```bash
cp .env.example .env
mkdir -p data
docker compose up --build -d
docker compose exec web job-radar create-user you@example.com --admin
```

Open [the dashboard](http://localhost:8805), sign in and configure your interests, rating weights and connections. Credentials are encrypted and private to your account. The dashboard binds to the server's loopback interface.

Choose editable search presets or let AI suggest queries from your profile. Preview and apply them, check your daily overview and browse full run history. See [your workspace](docs/personal-workspace.md).

Enable [Telegram commands](docs/telegram-commands.md) to run pipelines and check recent results from your bot.

Choose email, Telegram, both or neither in **Connectors → Notifications**. Results remain in the dashboard.

Track [applications](docs/applications.md) through screening, interviews and offers, record rejection or ghosting, and see your funnel.

Use [company notes](docs/company-library.md) to keep private plain-text notes across vacancies for the same employer, alongside per-position notes. Job Radar does not research companies on the web.

See [installation & configuration](docs/installation.md), [dashboard setup](docs/dashboard.md), [CLI usage](docs/usage.md), [operations](docs/operations.md) or [system health & alert setup](docs/observability-setup.md). Machine guidance: [AGENTS.md](AGENTS.md).

For a separate test account and OpenRouter/Telegram credentials from `.env`, see [development credentials](docs/development-credentials.md).

Set an optional [pipeline schedule](docs/scheduling.md) to run automatically every few hours or days.
