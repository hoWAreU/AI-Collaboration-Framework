# Changelog

## 1.1.0 — pending human release
- Versioned records (schema 2.0.0), structured approval and identities, task history, feedback and release SHA.
- Protected path semantics, project validator, negative tests, pinned dependencies and CI configuration.
- Bounded autonomy policy/run records, STATUS generation, templates and migration guide.
- Review fixes: cumulative run/cost/token caps across versions of the same policy_id (new authorization may change caps but never reset consumption); blocked review/history and feedback role/time validation, expanded negative tests and SHA-first quick start. Record schema remains 2.0.0.
- Breaking record changes: see docs/MIGRATION.md. No scheduler or authenticated identity enforcement is installed automatically. Release requires P0, real CI, independent review and human approval.

## 1.0.0 — 2026-12-15
- Initial model-neutral collaboration protocol, schemas, examples and templates.
