# 0018 — Employer review and compensation sources

- Status: Accepted
- Date: 2026-11-09
- Extends and partially supersedes [0017](0017-company-product-evidence-library.md): public-source scope, lookup outcomes and staged research. Other ownership and evidence policies remain in force.

## Context

Official company pages describe products and employer claims but cannot establish employee experience. Research needs international workplace/pay context without extra credentials, an unrestricted crawler or mandatory coverage on every source. Missing evidence must not become a negative rating, abort vacancy assessment or trigger repeated paid lookups.

## Decision

Use the account's existing OpenRouter key and research model. A research action has at most two separately reserved requests: the existing official-site search and one search across selected Indeed, Comparably and Levels.fyi domains together. Pin Exa, one search/tool step per request, 2,000 characters/result, three results for official research and six for review/pay research. Request only stale or explicitly retried invalid/ambiguous sources. A bounded combined search does not guarantee a result for every domain. Do not fetch model/user URLs from the VM or bypass access restrictions. Commercial datasets and direct website API credentials are not configured by this feature.

Expose account-owned source selections in Connections & budget, defaulting to all three. Automatic research still defaults off; preserve existing budgets. Both requests count against research and overall limits, including conservative search/context reservations. Budget/provider failure stops further research requests but retains already accepted official facts, attempt counts and charges. Vacancy assessment continues with available evidence. Worker restart never replays unfinished paid work.

Migration 008 adds shared `company_source_checks` and owner-scoped attempt `sources_json`. Shared checks contain source status, validated profile URL, observation/expiry time, research version and captured website, never a requesting account/run. Private attempt snapshots retain actual source outcomes. Missing/unavailable results are ordinary successful outcomes, cached for seven days across accounts. Found review/pay evidence expires after 90 days or is refreshed sooner according to the user's interval. Failed/partial/interrupted/budget work requires an explicit action for that account. Explicit refresh retries invalid/ambiguous sources and expired misses; it reuses unexpired missing results. A miss does not prove there is no profile or that an employer is poor.

Validate each source independently: require actual citation content, an allowed employer-profile path, a matching company slug and profile title. Do not inherit a parent/subsidiary profile or use body mentions of competitors as identity. Initial domains are `indeed.com` and subdomains, `indeed.de`, `indeed.co.uk`, `comparably.com` and `levels.fyi`. Unresolved profile-name variations remain unknown. Source states are found, not found, unavailable, ambiguous or invalid. One invalid source cannot discard another source's evidence. Invalid/refused top-level output remains a safe research error, distinct from a valid empty result.

Public observations are short contiguous source extracts. Keep complete surrounding clauses for parsed metrics, with explicit labels/denominators. Indeed numeric ratings retain their 1–5 scale; Comparably retains 0–100. Never convert letter grades, eNPS, ranks or percentiles. Table/letter-grade extracts can be stored with null numeric metadata. Counts, scope and dates require support in the quote. Indeed job security and advancement stays a combined measure. Source claims and employee opinions remain fallible evidence.

Levels.fyi supplies compensation extracts with null numeric metadata. Preserve quoted role, level, geography, currency, period and base/total distinctions where provided. Never annualize, convert currency or infer a vacancy's salary from company reports. Existing typed evidence gates remain in force. Do not average site scores or turn missing sources into zeros. Evaluator 3.1 and screening 2.1 add these instructions while preserving separate caches and historical snapshots. Source-selection changes alone do not invalidate assessments or start paid work.

Publish each stage and its source outcomes atomically after live account/run/website checks. Recheck automatic research and selected sources before requests/publication. Discard newly disabled source results while retaining the request charge and independently accepted sources. Administrator website correction retires public evidence and clears source checks. Company pages show shared source status; run/source history and bills remain private. Store no individual reviewer identity or full review collections.

## Consequences

The library can grow workplace/pay context using one existing key. Partial and empty coverage are normal, reviewable outcomes. Strict identity checks, English extraction labels, short excerpts and a six-result combined search limit coverage. Fuzzy profile linking and commercial API adapters remain separate work. Live provider compatibility/lookup quality require an explicitly authorized pilot; routine tests use mocks. Public documentation and representative pages were inspected without calling account AI APIs.

References: [OpenRouter search](https://openrouter.ai/docs/guides/features/server-tools/web-search), [Indeed reviews](https://www.indeed.com/companies), [Comparably FAQ](https://www.comparably.com/faq/), [Levels.fyi methodology](https://www.levels.fyi/about).
