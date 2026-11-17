# 0068: One dashboard contract and a clean pre-launch schema

Status: Accepted

Date: 2026-11-17

## Context

The application has not entered use. The user authorized the refactoring plan,
including entities and migrations. Historical dashboard compatibility branches
and archived research data have no deployed users to preserve.

## Decision

Use one CV-backed dashboard settings and frozen snapshot contract, with target
roles, optional additions, destination alternatives, shared languages and
known-evidence ranking. Unsupported snapshots fail explicitly. The independent
Germany engineering CLI remains unchanged.

Remove archived company research, observations, products, marks, associations,
aliases and ordinary invitations. Keep source identities, private plain company
notes and private first-admin bootstrap. Company notes never enter AI inputs.

Replace 32 historical migrations with `001_prelaunch.sql`; never reset or convert
an existing database on open. Keep distinct financial attempts/reservations,
application records, sessions and independent delivery checkpoints. See the
[entity inventory](schema-inventory.md).

Operations own explicit transactions; nested helpers join without committing.
Settings revisions protect whole-document edits, and section saves merge live
settings. Freeze owner-bound encrypted CV text when queuing work.

## Consequences

Pre-baseline development databases must be exported with their previous release
or explicitly reset with `scripts/develop.sh reset --confirm`. Reset stops and
deletes only the current branch development data, including its key. Production
data is untouched. Future migrations are forward-only.

This decision supersedes historical dashboard compatibility clauses. Their
privacy, ownership, budget, native-fallback and parser protections remain in
force. Workflow extraction and final verification follow separately.
