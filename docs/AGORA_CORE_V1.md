# AGORÀ CORE ∞ — v1 proposal

[Mappa dei progetti di Claudio Terzi](MAPPA_PROGETTI.md) — riferimenti, versioni e ruoli.

Concept: Claudio Terzi. Additive private command desk within the existing Agorà.
The public repository contains only code and neutral mission templates; no personal mission data.

## What works in the candidate
- Six mission types, 160-character objective, deterministic draft, success test, reversible first step and risk checks.
- Reviewable Council question using the existing authenticated pathway; never sends automatically. Existing drafts are never silently overwritten.
- Public repository snapshot with freshness, missing-data and failure labels. No claim about live agents.
- Explicit local JSON export. No new server, secrets, paid API, scheduler or persistent storage.
- Links to existing EDEN public reader, IDEA OS, the Soglia and Terzo Sguardo.

## Verification and limits
Run `node tests/test_agora_core.cjs`. Integration requires a browser test with the existing form and a production session authenticated by the owner. This feature does not modify ONDA, Council authorization, private archive retention, credentials or command handlers. It does not activate automation or change the existing decision policy. Do not equate public snapshot counts with verified live availability.

The 8 December 2026 source snapshot is a dated observation, not a fresh live audit. The next operational milestone is a independently evidenced second node and documented failover. Future cloud automation should be read-only and independently reviewed.

© 2026 Claudio Terzi — concept.
