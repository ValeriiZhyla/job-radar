# Pre-launch refactoring verification

Date: 2026-11-17

Status: Implementation complete; final evidence and commit references being recorded.

Scope: the authorized [refactoring plan](../docs/refactoring-plan.md), building on review-remediation commit `68512bd`. This is an implementation review and regression verification, not an independent audit.

The dashboard now has one CV-backed settings/snapshot contract, current destination alternatives, shared languages and known-evidence ranking. Retired company research/evidence/products/marks/aliases/associations and ordinary invitations are removed. Plain company notes never enter AI inputs. The Germany engineering CLI remains independent.

The clean baseline replaces 32 migrations and reduces the schema from 62 tables to 52. Pre-baseline databases fail explicitly without erasure. Settings have optimistic revisions; nested write helpers join their caller's transaction. Web workflows and inbox/results/run/notification code have separate modules. Browser helpers share owner/UI validation and deadlines, preserve native forms and protect drafts entered before modules finish loading.

Verification completed:

- Full offline run: **897 passed, 87 skipped**. The two later browser regression cases increase the current default skip count; they passed in Chromium and WebKit. Follow-up checks passed for revision mutations/delivery (**70**) and source/location cleanup (**40**).
- Functional browsers: **87 distinct cases passed**, including native forms, 200% text, CV replacement, switches, account/deployment mismatch rejection, stalled refresh recovery and delayed-module draft protection. The final broad sweep passed 86; its remaining mobile navigation fixture was corrected and all three cases of that workflow passed on rerun.
- Controlled browser benchmark: **1 passed**, using 232 owner-visible positions and 45 ms injected request latency, run separately from functional/offline suites.
- Intermediate contract/schema tree: **51 checks passed**; the actual staged tree passed **13 contract/render checks** and its generated inventory check before commit.
- Package build, JavaScript syntax, generated inventory and production/development Compose configuration passed.
- Disposable Compose build/startup: web, worker and networkless CV parser healthy; HTTP health passed; 52 tables, one baseline migration, zero accounts, integrity `ok`, no foreign-key violations and a durable worker heartbeat. A synthetic DOCX completed the real isolated parser round trip. Rebuilding/reopening retained the schema and key. The final container serves the same frontend bytes as the workspace.

The Docker host's default network pools were exhausted. Verification used an inspected, unused explicit subnet in a temporary override for its own project; no other network/stack was removed. Verification services are stopped after inspection. All databases used for tests were temporary/disposable. No production database, key, account or deployment was reset; no real provider generation or message was sent.

The [entity inventory](../docs/schema-inventory.md) records ownership, consumers, retention and erasure. [0068](../docs/0068-prelaunch-current-contract-and-schema.md) records the breaking pre-launch baseline and explicit branch reset procedure. Historical migration SQL remains in Git.
