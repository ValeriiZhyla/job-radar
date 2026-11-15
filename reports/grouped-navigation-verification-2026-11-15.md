# Grouped workspace navigation verification — 2026-11-15

Scope: replace the flat Discovery workspace menu with daily Job search and secondary Search customization, Metadata and Settings groups. See [0048](../docs/0048-task-focused-workspace-navigation.md).

## Verified behavior

- Six offline browser flows passed across 320px Chromium, 375px WebKit and 1440px Chromium, with JavaScript enabled and disabled (35.15s). Daily links remain directly visible; the desktop/no-JavaScript More control stays hidden. Secondary disclosures support keyboard activation, destination selection, Back, account access and logout. Administration is absent for ordinary accounts.
- All expanded groups reflow without page-level horizontal overflow at 100% and 200% root text size. The narrowest primary layout puts icons above full labels to avoid splitting Applications. No smaller typography or clipped overflow was introduced.
- Enhanced navigation preserves the sidebar object and synchronizes active group state. Native links, disclosures and logout work without JavaScript. History assertions wait for the destination view, since browser history updates its URL before the asynchronous content arrives.
- Focused offline navigation/dashboard/font-cache checks: 34 passed, 10 opt-in browser skips. Existing browser flows were adapted to open the visible group before selecting destinations or signing out; their assertions and feature behavior remain intact. Required PR CI covers the full offline suite, package build and Compose validation; the PR review records additional browser regression results.
- An isolated branch Compose stack built and reached web/worker readiness using `.env.example`, independent data and loopback port 8875. A synthetic administrator accessed Overview, Preferences, Company notes, Account and Administration successfully. Private responses remained `no-store`; internal health returned 200.

## Existing test-fixture updates

The broad dashboard smoke flow now supplies the required desired-work profile field, confirms the save before leaving, and uses the current AI usage history heading. The company form check uses the current optional scale label. Its account-navigation assertion waits for enhanced navigation. These repair older expectations without changing application validation or behavior.

The first PR CI attempt passed 796 offline cases but failed the concurrent-registration fixture at its setup barrier. That fixture created the first master key concurrently in eight threads, unlike the application's startup-before-requests lifecycle. Initialize its temporary key before releasing concurrent requests; keep all eight actual registration requests and the exact-one-user/mail assertions. No production key or encryption code changes. The focused concurrency case passes; the final exact-head CI is required before merge.

## Boundaries

No provider/source/Telegram/email requests, production-user impersonation or development import of production credentials. No database, worker, scheduling, ranking, session-policy or authorization changes. All existing routes and persistent data remain compatible. This refactor retains the existing authenticated navigation round trips and makes no new latency guarantee.

Screenshots were inspected locally for daily navigation at phone and desktop sizes. Browser observations use synthetic data and are not claims about every browser, network or screen size.
