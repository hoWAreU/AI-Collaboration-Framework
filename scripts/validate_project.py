"""Validate ACF schema v2 records in a real project directory (Python 3.11+)."""
import argparse
from collections import defaultdict
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import sys
from urllib.parse import urlsplit
from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
FORMATS = FormatChecker()

@FORMATS.checks("date-time", raises=(ValueError, OverflowError))
def valid_datetime(value):
    if not isinstance(value, str):
        return True
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:\d{2})", value):
        return False
    datetime.fromisoformat(value)
    return True

@FORMATS.checks("uri", raises=ValueError)
def valid_uri(value):
    if not isinstance(value, str):
        return True
    if re.search(r'[\s\\<>"]|%(?![0-9A-Fa-f]{2})', value):
        return False
    parsed = urlsplit(value)
    return bool(re.fullmatch(r"[A-Za-z][A-Za-z0-9+.-]*", parsed.scheme)
                and (parsed.netloc if parsed.scheme in ("http", "https") else parsed.path))

class Invalid(ValueError):
    pass

def require(test, message):
    if not test:
        raise Invalid(message)

def read(path):
    def unique(pairs):
        result = {}
        for k, v in pairs:
            require(k not in result, f"duplicate JSON key: {k}")
            result[k] = v
        return result
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique)

def when(value):
    return datetime.fromisoformat(value)

def same_actor(a, b):
    """Conservative nominal identity: shared known account OR same agent name."""
    aa, bb = (x["platform_account"].strip().casefold() for x in (a, b))
    return (a["agent"].strip().casefold() == b["agent"].strip().casefold()
            or (aa != "unknown" and bb != "unknown" and aa == bb))

PROTECTED = ("collab/", "reviews/", "AGENTS.md", "schemas/", ".github/")
def path_ok(path, directory=False):
    require(isinstance(path, str) and bool(path) and path == path.strip(), "empty/invalid path")
    require(not re.search(r'[\\:*?\[\]\x00-\x1f]', path) and not path.startswith("/"), f"unsafe path: {path}")
    require(directory or not path.endswith("/"), f"expected file path: {path}")
    pieces = (path[:-1] if path.endswith("/") else path).split("/")
    require(all(p not in ("", ".", "..") for p in pieces), f"unsafe path: {path}")
    return path

def contains(rule, path):
    # Case-insensitive comparison also protects case-insensitive checkouts.
    rule, path = rule.casefold(), path.casefold()
    return path.startswith(rule) if rule.endswith("/") else path == rule

def safe_rule(rule):
    path_ok(rule, True)
    for p in PROTECTED:
        require(not (contains(p, rule) or contains(rule, p)
                     or rule.rstrip("/").casefold() == p.rstrip("/").casefold()), f"protected path: {rule}")

def scope(rules, paths):
    for r in rules:
        safe_rule(r)
    for p in paths:
        path_ok(p)
        require(not any(contains(r, p) for r in PROTECTED), f"protected changed path: {p}")
        require(any(contains(r, p) for r in rules), f"out of scope: {p}")

def schema_validate(kind, record):
    schema = read(ROOT / "schemas" / f"{kind}.schema.json")
    Draft202012Validator.check_schema(schema)
    errors = sorted(Draft202012Validator(schema, format_checker=FORMATS).iter_errors(record), key=lambda e: str(e.path))
    if errors:
        raise Invalid(f"{kind}: {errors[0].json_path}: {errors[0].message}")
    return record

NEXT = {"proposed":"human", "approved":None, "in_progress":None,
        "submitted":"reviewer", "in_review":"reviewer", "changes_requested":None,
        "accepted":"human", "released":None, "blocked":"human", "cancelled":None}
EDGES = {"proposed":{"approved","cancelled"}, "approved":{"in_progress","blocked","cancelled"},
         "in_progress":{"submitted","blocked","cancelled"}, "submitted":{"in_review","blocked","cancelled"},
         "in_review":{"accepted","changes_requested","blocked","cancelled"},
         "changes_requested":{"in_progress","blocked","cancelled"},
         "accepted":{"released","cancelled"}, "released":set(), "cancelled":set()}
def history(task):
    current, resume, last = None, None, None
    for event in task["history"]:
        old, new, actor, time = event["from"], event["to"], event["actor"], when(event["at"])
        require(old == current and (last is None or time >= last), "history chain/time")
        if old is None:
            require(new == "proposed" and actor["role"] in ("human","architect"), "initial history")
        elif old == "blocked":
            require(new in (resume, "cancelled") and actor["role"] == "human", "invalid blocked resume")
        else:
            require(new in EDGES[old], f"illegal transition {old}->{new}")
            if new in ("approved","released","cancelled"):
                require(actor["role"] == "human", "human-only transition")
            elif new in ("in_review","accepted","changes_requested"):
                require(actor["role"] == "reviewer", "reviewer-only transition")
            elif new in ("in_progress","submitted"):
                require(actor["role"] == task["owner"]["role"] and same_actor(actor, task["owner"]), "wrong implementer")
        if new == "approved":
            ap = task["approval"]
            require(ap is not None and same_actor(actor, ap["by"]) and when(ap["at"]) <= time, "approval mismatch")
        if new == "blocked":
            resume = old
        elif old == "blocked":
            resume = None
        current, last = new, time
    require(current == task["status"] and resume == task["resume_to"], "history final state")
    expected = NEXT[current]
    if current in ("approved","in_progress","changes_requested"):
        expected = task["owner"]["role"]
    require(task["next_actor"] == expected, "wrong next_actor")
    if current == "released":
        require(task["history"][-1]["sha"] == task["release_sha"], "release SHA mismatch")
    if current in ("submitted","in_review","changes_requested","accepted","released"):
        require(bool(task["branch"] and task["pr"]), "branch/PR required")
    require(task["owner"]["role"] in ("implementer","specialist","researcher"), "invalid task owner")
    path_ok(task["spec_ref"]["path"])

def verify_checks(record, criteria, required, complete):
    ids = [c["criterion_id"] for c in record["checks"]]
    require(len(ids) == len(set(ids)) and set(ids) <= criteria, "duplicate/unknown criterion")
    require(not required or bool(ids), "empty required checks")
    if complete:
        require(required <= set(ids), "missing required review checks")
        if record["decision"] == "accepted":
            require(required <= {c["criterion_id"] for c in record["checks"] if c["result"] == "PASS"}, "required criterion failed")
            require(not any(f["severity"] in ("major","blocker") for f in record["findings"]), "blocking findings")

def index(records, key):
    out = {}
    for r in records:
        k = key(r)
        require(k not in out, f"duplicate record: {k}")
        out[k] = r
    return out

def validate_project(project, as_of=None):
    project = Path(project).resolve()
    as_of = as_of or datetime.now(timezone.utc)
    def load(kind, path):
        require(not path.is_symlink() and path.resolve().is_relative_to(project), "record escapes project")
        try:
            return schema_validate(kind, read(path))
        except (ValueError, OSError) as exc:
            raise Invalid(f"{path}: {exc}") from exc
    def records(kind, folder):
        return [load(kind, p) for p in sorted((project / folder).glob("*.json"))]
    config = load("config", project / "collab/config.json")
    for role, actor in config["roles"].items():
        require(role == actor["role"], "configured role mismatch")
    tasks = index(records("task","collab/tasks"), lambda x:x["task_id"])
    handoffs = index(records("handoff","collab/handoffs"), lambda x:(x["task_id"],x["revision"]))
    reviews = index(records("review","reviews"), lambda x:(x["task_id"],x["revision"]))
    feedback = index(records("feedback","collab/feedback"), lambda x:x["feedback_id"])
    policies = index(records("policy","collab/policies"), lambda x:(x["policy_id"],x["policy_version"]))
    runs = index(records("run","collab/runs"), lambda x:x["run_id"])
    for tid, task in tasks.items():
        scope(task["allowed_paths"], [])
        history(task)
        ids = [c["id"] for c in task["acceptance"]]
        require(len(ids) == len(set(ids)), "duplicate acceptance id")
        hs = sorted((h for (t,_),h in handoffs.items() if t == tid), key=lambda h:h["revision"])
        require([h["revision"] for h in hs] == list(range(1,len(hs)+1)), "nonconsecutive revisions")
        for h in hs:
            require(h["base_sha"] == task["base_sha"] and h["actor"]["role"] == task["owner"]["role"] and same_actor(h["actor"],task["owner"]), "handoff base/actor mismatch")
            scope(task["allowed_paths"], h["changed_paths"])
            verify_checks(h,set(ids),{c["id"] for c in task["acceptance"] if c["required"]},False)
            r = reviews.get((tid,h["revision"]))
            if r:
                require(r["base_sha"] == h["base_sha"] and r["result_sha"] == h["result_sha"], "review SHA mismatch")
                require(r["reviewer"]["role"] == "reviewer" and not same_actor(h["actor"],r["reviewer"]), "self/shared-account review")
                if task["risk"] == "high":
                    require(not same_actor(r["reviewer"],config["roles"]["architect"]), "high-risk architect review")
                require(when(r["created_at"]) >= when(h["created_at"]), "review before handoff")
                verify_checks(r,set(ids),{c["id"] for c in task["acceptance"] if c["required"]},True)
        submitted_events = [e for e in task["history"] if e["to"]=="submitted" and e["from"]!="blocked"]
        require(len(submitted_events)==len(hs), "submission history/revision count mismatch")
        # Every revision must have a matching history submission, not only the latest.
        revision = 0
        blocked_reviews = set()
        for event in task["history"]:
            if event["from"] == "blocked":
                continue  # resume is not a second submission or review decision
            if event["to"]=="submitted":
                revision += 1
                h=hs[revision-1]
                require(event["sha"]==h["result_sha"] and same_actor(event["actor"],h["actor"]), "submitted SHA/actor mismatch")
                require(when(h["created_at"]) >= when(event["at"]), "handoff before submission")
            elif event["to"] in ("accepted","changes_requested"):
                r=reviews.get((tid,revision))
                require(r is not None and r["decision"]==event["to"] and r["result_sha"]==event["sha"] and same_actor(r["reviewer"],event["actor"]), "review history mismatch")
                require(when(r["created_at"]) <= when(event["at"]), "review after decision")
            elif event["to"]=="blocked" and event["from"]=="in_review":
                r=reviews.get((tid,revision))
                if (r is not None and r["decision"]=="blocked"
                        and event["actor"]["role"]=="reviewer"
                        and same_actor(event["actor"],r["reviewer"])
                        and event["sha"]==r["result_sha"]
                        and when(r["created_at"]) <= when(event["at"])):
                    blocked_reviews.add(revision)
        for h in hs:
            r=reviews.get((tid,h["revision"]))
            if r is not None and r["decision"]=="blocked":
                require(h["revision"] in blocked_reviews, "blocked review history mismatch")
        if task["status"] in ("submitted","in_review","changes_requested","accepted","released"):
            require(bool(hs), "missing handoff")
            latest = hs[-1]
            submitted = submitted_events
            require(submitted and submitted[-1]["sha"] == latest["result_sha"], "submitted SHA mismatch")
            if task["status"] in ("changes_requested","accepted","released"):
                r = reviews.get((tid,latest["revision"]))
                expected = "changes_requested" if task["status"]=="changes_requested" else "accepted"
                require(r is not None and r["decision"] == expected, "latest review decision missing")
                transitions = [e for e in task["history"] if e["to"]==expected and e["from"]!="blocked"]
                require(transitions and transitions[-1]["sha"]==latest["result_sha"] and same_actor(transitions[-1]["actor"],r["reviewer"]), "review history mismatch")
    require(all(t in tasks for t,_ in handoffs), "orphan handoff")
    require(set(reviews) <= set(handoffs), "orphan review")
    for f in feedback.values():
        h = handoffs.get((f["task_id"],f["revision"]))
        require(h is not None and f["result_sha"]==h["result_sha"], "orphan/mismatched feedback")
        require(when(f["created_at"]) >= when(h["created_at"]), "feedback before handoff")
        if f["disposition"] != "note":
            require(f["actor"]["role"] in ("human","reviewer"), "invalid feedback decision actor")
    latest_policies = {}
    for (pid,version),p in policies.items():
        require(when(p["starts_at"]) < when(p["ends_at"]), "policy period")
        if p["approval"]:
            require(when(p["approval"]["at"]) <= when(p["starts_at"]), "late policy approval")
        scope(p["allowed_paths"],[])
        require(set(p["allowed_tasks"]) <= set(tasks), "unknown allowed task")
        if pid not in latest_policies or version > latest_policies[pid]["policy_version"]:
            latest_policies[pid] = p
    if config["autonomy_enabled"]:
        require(any(p["enabled"] and when(p["starts_at"]) <= as_of < when(p["ends_at"]) for p in latest_policies.values()), "autonomy without valid policy")
    keys, groups, policy_groups = set(), defaultdict(list), defaultdict(list)
    for run in runs.values():
        k=(run["policy_id"],run["policy_version"])
        p=policies.get(k)
        require(p is not None and p["enabled"] and p["approval"], "run without approved enabled policy")
        start, finish, scheduled = (when(run[k]) for k in ("started_at","finished_at","scheduled_at"))
        require(when(p["starts_at"]) <= scheduled <= start <= finish <= when(p["ends_at"]), "run chronology/window")
        require((finish-start).total_seconds() <= 60*p["max_minutes_per_run"], "run time quota")
        require(len(run["sources"]) <= p["max_sources_per_run"] and len(run["written_paths"]) <= p["max_writes_per_run"], "run source/write quota")
        require(len({s["url"] for s in run["sources"]}) == len(run["sources"]), "duplicate source URL")
        for source in run["sources"]:
            parsed=urlsplit(source["url"])
            require(parsed.scheme in ("http","https") and parsed.hostname in p["allowed_source_hosts"], "source host not allowed")
            require(start <= when(source["retrieved_at"]) <= finish, "source retrieval time")
        scope(p["allowed_paths"],run["written_paths"])
        if run["task_id"] is None:
            require(run["outcome"] in ("no_new_task","blocked","expired") and not run["written_paths"], "missing run task")
        else:
            require(run["task_id"] in p["allowed_tasks"] and run["outcome"] != "no_new_task", "run task not allowed")
        dedup=(run["policy_id"],run["idempotency_key"])
        require(dedup not in keys, "duplicate idempotency key")
        keys.add(dedup)
        groups[k].append(run)
        policy_groups[run["policy_id"]].append(run)
    for k, rs in groups.items():
        p=policies[k]
        require(len(rs)<=p["max_runs"], "run count quota")
        require(sum(r["cost_microunits"] for r in rs)<=p["max_total_cost_microunits"], "cost quota")
        require(sum(r["tokens"] for r in rs)<=p["max_total_tokens"], "token quota")
        rs.sort(key=lambda r:when(r["started_at"]))
        require(all(when(a["finished_at"])<=when(b["started_at"]) for a,b in zip(rs,rs[1:])), "overlapping runs")
    # Total caps are cumulative within policy_id, never reset by a new version.
    # Check each enabled version against all runs on that version and earlier
    # versions, including versions that currently have no runs of their own.
    # Disabled versions are stop records, not new budget authorizations.
    for (pid,version), p in policies.items():
        if not p["enabled"]:
            continue
        prior=[r for r in policy_groups[pid] if r["policy_version"]<=version]
        require(len(prior)<=p["max_runs"], "cumulative run count quota")
        require(sum(r["cost_microunits"] for r in prior)<=p["max_total_cost_microunits"], "cumulative cost quota")
        require(sum(r["tokens"] for r in prior)<=p["max_total_tokens"], "cumulative token quota")
    for rs in policy_groups.values():
        rs.sort(key=lambda r:when(r["started_at"]))
        require(all(when(a["finished_at"])<=when(b["started_at"]) for a,b in zip(rs,rs[1:])), "overlapping policy versions")
    return tasks

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project",type=Path)
    parser.add_argument("--as-of",help="UTC ISO timestamp for reproducible policy validation")
    parser.add_argument("--status",action="store_true",help="print generated STATUS index (read only)")
    args=parser.parse_args()
    try:
        if args.as_of:
            require(valid_datetime(args.as_of), "invalid --as-of")
        tasks=validate_project(args.project,when(args.as_of) if args.as_of else None)
        if args.status:
            print("| Task | Status | Next actor | Updated UTC |")
            print("|---|---|---|---|")
            for tid,t in sorted(tasks.items()):
                print(f"| {tid} | {t['status']} | {t['next_actor'] or '-'} | {t['history'][-1]['at']} |")
        else:
            print(f"PASS: {len(tasks)} task(s); schema and cross-record checks")
    except (Invalid,ValueError,OSError) as exc:
        print(f"FAIL: {exc}",file=sys.stderr)
        return 1
    return 0

if __name__=="__main__":
    sys.exit(main())
