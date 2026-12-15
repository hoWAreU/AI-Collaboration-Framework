from pathlib import Path
import json
from datetime import datetime
from jsonschema import Draft202012Validator, FormatChecker

root = Path(__file__).resolve().parents[1]
def read(path):
    return json.loads((root / path).read_text(encoding="utf-8"))
def check(condition, message):
    if not condition:
        raise ValueError(message)
def validate(kind, path):
    schema = read(f"schemas/{kind}.schema.json")
    Draft202012Validator.check_schema(schema)
    data = read(path)
    Draft202012Validator(schema, format_checker=FormatChecker()).validate(data)
    return data

t = validate("task", "examples/task.json")
h = validate("handoff", "examples/handoff.json")
r = validate("review", "examples/review.json")
p = validate("policy", "examples/policy.json")
run = validate("run", "examples/run.json")
validate("config", "templates/project/collab/config.example.json")
check(t["task_id"] == h["task_id"] == r["task_id"], "task mismatch")
check(t["base_sha"] == h["base_sha"] and h["result_sha"] == r["result_sha"], "SHA mismatch")
check(h["revision"] == r["revision"], "revision mismatch")
check(h["actor"] != r["reviewer"], "self review")
check(set(h["changed_paths"]) <= set(t["allowed_paths"]), "example scope violation")
required = {c["id"] for c in t["acceptance"] if c["required"]}
checks = r["checks"]
check(len({c["criterion_id"] for c in checks}) == len(checks), "duplicate checks")
if r["decision"] == "accepted":
    check(required <= {c["criterion_id"] for c in checks if c["result"] == "PASS"}, "required criteria not passed")
    check(not any(f["severity"] in ("blocker", "major") for f in r["findings"]), "blocking findings")
check(datetime.fromisoformat(p["starts_at"]) < datetime.fromisoformat(p["ends_at"]), "invalid policy period")
if p["read_only"]:
    check(p["max_writes_per_run"] == 0 and not p["allowed_paths"], "read-only violation")
if p["enabled"]:
    check(bool(p["approval_ref"]), "approval missing")
check(datetime.fromisoformat(run["started_at"]) <= datetime.fromisoformat(run["finished_at"]), "invalid run chronology")
print("PASS: six schemas and synthetic records; example cross-record checks")
