# 0134: Remote MCP multi-tenant hardening, fair concurrency queue, and live admin controls

- Status: Accepted
- Date: 2026-12-07
- Extends: [0133](0133-remote-mcp-oauth-and-prompt-injection-containment.md), [0118](0118-system-health-telemetry-and-admin-alerts.md), [0123](0123-prepublication-hardening-and-sqlite-scaling.md).

## Context

[ADR 0133](0133-remote-mcp-oauth-and-prompt-injection-containment.md) established remote MCP over Streamable HTTP with built-in OAuth 2.1 and prompt-injection containment. Hardening that surface for hosted multi-tenant deployments (hundreds of accounts sharing one `web` container and SQLite database) surfaced five operational gaps:

1. **Multi-tenant resource fairness**: per-grant quotas alone do not stop one user with multiple grants—or a burst of concurrent clients—from saturating `web` worker threads, SQLite connections, or rate budgets for other tenants.
2. **Database & memory resilience under abuse**: unindexed event/client timestamps, long 24-hour ungranted client retention, unbounded pending authorize rows, unbounded `limited`/`rejected` event logging, and redundant Bearer DB lookups per request all amplify SQLite contention under spoofed or abusive traffic.
3. **Runtime tuning & emergency controls**: administrators need `.env` server defaults (`JOB_RADAR_MCP_*`) and a live **Administration → Remote MCP** (`/admin?view=mcp`) control panel to switch endpoint modes, pause registrations, inspect aggregate traffic, and adjust quotas/concurrency without restarting `web`.
4. **Live activation without restarts**: requiring `JOB_RADAR_REMOTE_MCP=true` at container startup forced an `.env` edit and `web` restart to enable remote MCP on an already-HTTPS deployment.
5. **Browser consent compatibility**: serving `/oauth/consent` with `Referrer-Policy: no-referrer` caused Chromium to send `Origin: null` on form `POST`, triggering `403 Origin check failed`, while global `app.js` autosave scripts could inadvertently auto-submit consent controls.

## Decision

### 1. Live admin activation and four endpoint modes

- On deployments with an HTTPS `JOB_RADAR_PUBLIC_ORIGIN` and `Secure` session cookies, the `/oauth/*`, `/.well-known/oauth-*`, `/mcp`, `/oauth/consent`, and Connected apps revocation routes are mounted and gated dynamically by `endpoint_mode` persisted in `app_settings` (`mcp_oauth_config`):
  - `disabled` — default when `JOB_RADAR_REMOTE_MCP=false`; all remote MCP and OAuth routes return `404` and **Account → Connected apps** stays hidden.
  - `active` — default when `JOB_RADAR_REMOTE_MCP=true` (startup still fails closed without HTTPS + Secure cookies); full OAuth and `/mcp` access.
  - `read_only` — existing OAuth and read tools work; write and `run` tool calls are refused cleanly.
  - `paused` — `/mcp` returns `503` while existing grants remain visible and revocable in Connected apps.
- On non-HTTPS or non-Secure-cookie deployments, `/oauth/*` and `/mcp` are never mounted (`404`), `/admin?view=mcp` displays an **Unavailable** status explaining the requirement, and activation requests fail closed with `400`.
- `StreamableHTTPSessionManager` is instantiated per ASGI lifespan entry so repeated or nested app lifespans initialize cleanly.

### 2. Three-tier quotas, verified-grant rate limits, and `FairQueue`

- **HTTP rate limiting** (`/mcp`): verified Bearer grants are cached on request state (`_ScopedBearerAuthBackend`) so auth and rate limiting share one SQLite lookup; verified calls enforce per-grant (`120/m`), per-user (`180/m`), per-IP (`3600/m`), and global (`4000/m`) buckets. Missing or invalid Bearer tokens short-circuit under strict per-IP (`anon_ip`) limits without touching per-grant/user state.
- **Three-tier write & run quotas**: write and `start_run` calls enforce per-grant (`30/10m`, `120/day`; `1/10m`, `6/day`), per-user (`60/10m`, `240/day`; `2/10m`, `10/day`), and global (`600/10m`, `4000/day`; `30/10m`, `150/day`) caps, all configurable via `.env` defaults and `/admin?view=mcp`.
- **Fair concurrency queue (`FairQueue`)**: `/mcp` execution is bounded by an async fair scheduler (defaults: `12` global concurrent calls, burst `3` per user, guaranteed round-robin minimum of `1` active slot per waiting user, `8` queued per user, `128` global queue, `15s` queue timeout returning `503 Retry-After`).

### 3. Storage bounds, indexes, and fault tolerance

- Migration `021_mcp_oauth_grant_events.sql` adds timestamp indexes on `mcp_oauth_grant_events` and `mcp_oauth_clients`, supporting O(log n) pruning and single window-function Connected apps event queries.
- Ungranted DCR clients expire after 1 hour (with >15-minute stale eviction when the global cap is reached); users are capped at 25 active grants; pending authorize requests are capped at 2,000 globally; rotated refresh tokens are pruned after 7 days; and `limited`/`rejected` audit rows & abuse telemetry are capped at 20 per 15 minutes per grant.
- Best-effort `last_used_at` updates use a short SQLite lock timeout (`500ms`), `'rejected'` audit writes and health telemetry (`sqlite.error`, `mcp.error`) are exception-guarded so lock contention degrades gracefully without dropping valid reads or crashing handlers, and frozen `mcp` SDK errors (`RegistrationError`, `TokenError`, `AuthorizeError`) are always raised outside `store.transaction()`.

### 4. Server defaults and `/admin?view=mcp`

- `JOB_RADAR_MCP_*` environment variables (passed to `web` only in `compose.yaml`) define deployment defaults for concurrency, HTTP rate limits, write/run quotas, and open registration.
- **Administration → Remote MCP** (`/admin?view=mcp`) lets administrators inspect aggregate active grants/clients, 24h tool/rate/queue metrics, live queue depth, and recent audit events (no private user content or credentials), change `endpoint_mode`, toggle open DCR, adjust runtime limits (with `RECENT_AUTH` and `admin_operation_events` auditing), or reset overrides back to `.env` server defaults.

### 5. Consent and Connected apps hardening

- `/oauth/consent` keeps `Referrer-Policy: same-origin` (while all non-consent `/oauth/*` endpoints retain `no-referrer`) so same-origin browser `POST`s preserve `Origin` and pass CSRF/Origin checks.
- The consent form sets `data-no-dirty` (preventing global `app.js` autosave submission), preserves selected capability checkboxes across `428` step-up re-authentication, and **Account → Connected apps** displays the `/mcp` endpoint URL alongside clickable client metadata links.

## Consequences

- Hosted deployments can activate, throttle, put into read-only/paused maintenance, or disable Remote MCP live from `/admin?view=mcp` without editing `.env` or restarting containers, while keeping non-HTTPS deployments fail-closed.
- Multi-tenant traffic is isolated across HTTP rate limits, three-tier write/run quotas, and fair round-robin concurrency queuing, keeping `web` responsive under bursty or abusive MCP clients.
- All limits remain observable in `/admin?view=mcp` and tuneable both declaratively (`.env`) and operationally (persisted `app_settings` overrides with one-click reset).
