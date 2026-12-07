# Haulitz — Dual-Agent Workspace Guide

- **Live Gateway:** https://haulitz.allensimeonfletcher.workers.dev/
- **Repository:** https://github.com/AllenFletcherAI/Haulitz
- **Verify:** `node tests/verify_haulitz.js` (`30/30` deterministic scenarios)
- **Rules:** Keep zero floating-point drift (64-bit integer cents / DIN 1333), deterministic statutory guardrails (ISO 6346, UStG, GoBD SHA-256), and parameterized SQL/C# staging.
- **Agents:** Antigravity is primary; use Claude Code for deep refactoring or multi-domain verification audits. Record architectural changes in `docs/`.
