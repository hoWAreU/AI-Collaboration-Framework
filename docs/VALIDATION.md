# Validation
JSON Schema draft 2020-12 defines record shape; it does not enforce repository permissions, transitions, timestamps, cross-record constraints or scheduling.
Install Python dependency: python -m pip install -r requirements.txt
Run: python scripts/validate_examples.py
The script checks each schema and all synthetic examples, plus task/handoff/review IDs, SHA, required acceptance results, actor separation, no major/blocker on acceptance, and autonomy policy consistency. Real projects must also review actual commits, human approval and allowed paths. Placeholder example SHAs are fictional and must never be treated as real evidence.
No CI, actual agent integration, schedule or branch protection is automatically installed by this release.
