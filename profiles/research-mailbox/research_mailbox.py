#!/usr/bin/env python3
"""Opt-in, standard-library-only research mailbox. No model calls or scheduler."""
import argparse
import hashlib
import json
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit

VERSION = "acf-research-mailbox/0.1"
ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_-]{0,79}$")
STAMP = re.compile(r"^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:\.\d{1,6})?Z$")
FILES = {
    "request": "request.json",
    "claim": "claim.json",
    "result": "result.json",
    "review": "review.json",
    "cancel": "cancel.json",
}
COMMON = {"schema_version", "kind", "task_id", "actor", "created_at"}
FIELDS = {
    "request": {"assignee", "approval_ref", "objective", "criteria", "basis_ref", "expires_at"},
    "claim": set(),
    "result": {"outcome", "summary", "sources", "facts", "inferences", "uncertainties"},
    "review": {"decision", "result_sha256", "note"},
    "cancel": {"note"},
}

class MailboxError(ValueError):
    pass

def require(condition, message):
    if not condition:
        raise MailboxError(message)

def unique_object(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, "duplicate JSON key: " + key)
        result[key] = value
    return result

def read_json(path):
    require(path.is_file() and not path.is_symlink(), f"not a regular record: {path.name}")
    require(path.stat().st_size <= 256_000, "record exceeds 256 KB")
    try:
        return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_object,
                          parse_constant=lambda value: (_ for _ in ()).throw(MailboxError("invalid JSON constant")))
    except (UnicodeError, json.JSONDecodeError, OSError) as exc:
        raise MailboxError(f"invalid JSON: {path.name}: {exc}") from exc

def canonical_hash(record):
    # Defined for this profile's strings/lists/objects only, NOT general JCS.
    raw = json.dumps(record, ensure_ascii=False, sort_keys=True,
                     separators=(",", ":"), allow_nan=False).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()

def timestamp(value):
    require(isinstance(value, str) and STAMP.fullmatch(value), "expected UTC ISO timestamp ending in Z")
    try:
        return datetime.fromisoformat(value[:-1] + "+00:00")
    except ValueError as exc:
        raise MailboxError("invalid UTC timestamp") from exc

def now_utc():
    return datetime.now(timezone.utc)

def nonempty(value, name):
    require(isinstance(value, str) and value.strip() and len(value) <= 16000, f"invalid {name}")
    try:
        value.encode("utf-8")
    except UnicodeError as exc:
        raise MailboxError(f"invalid Unicode {name}") from exc

def text_list(value, name, min_items=0, max_items=30):
    require(isinstance(value, list) and min_items <= len(value) <= max_items, f"invalid {name} list")
    for item in value:
        nonempty(item, name)

def https_url(value):
    nonempty(value, "source URL")
    try:
        u = urlsplit(value)
        require(u.scheme == "https" and u.hostname and not u.username and not u.password
                and not any(ch.isspace() or ord(ch) < 32 for ch in value), "source must be an HTTPS URL without credentials")
    except MailboxError:
        raise
    except ValueError as exc:
        raise MailboxError("invalid source URL") from exc

def check_record(x):
    require(isinstance(x, dict), "record must be an object")
    kind = x.get("kind")
    require(isinstance(kind, str) and kind in FILES, "unknown record kind")
    require(set(x) == COMMON | FIELDS[kind], f"unexpected/missing fields in {kind}")
    require(x["schema_version"] == VERSION, "unsupported profile version")
    require(isinstance(x["task_id"], str) and ID.fullmatch(x["task_id"]), "invalid task ID")
    nonempty(x["actor"], "actor")
    at = timestamp(x["created_at"])
    if kind == "request":
        for name in ("assignee", "approval_ref", "objective", "basis_ref"):
            nonempty(x[name], name)
        require(x["actor"] != x["assignee"], "request approver must differ from researcher")
        text_list(x["criteria"], "criteria", 1, 10)
        require(at < timestamp(x["expires_at"]), "request deadline must follow creation")
    elif kind == "result":
        require(x["outcome"] in ("submitted", "blocked"), "invalid result outcome")
        nonempty(x["summary"], "summary")
        for field in ("facts", "inferences", "uncertainties"):
            text_list(x[field], field)
        require(isinstance(x["sources"], list) and len(x["sources"]) <= 20, "invalid sources")
        if x["outcome"] == "submitted":
            require(x["sources"], "submitted research needs at least one source")
            require(x["facts"] or x["inferences"] or x["uncertainties"], "empty research")
        seen = set()
        for source in x["sources"]:
            require(isinstance(source, dict) and set(source) == {"url", "accessed_at", "note"}, "invalid source fields")
            https_url(source["url"])
            require(source["url"] not in seen, "duplicate source")
            seen.add(source["url"])
            require(timestamp(source["accessed_at"]) <= at, "source timestamp is after result")
            nonempty(source["note"], "source note")
    elif kind == "review":
        require(x["decision"] in ("accepted", "changes_requested"), "invalid human review decision")
        require(isinstance(x["result_sha256"], str) and re.fullmatch(r"[a-f0-9]{64}", x["result_sha256"]), "invalid result hash")
        nonempty(x["note"], "review note")
    elif kind == "cancel":
        nonempty(x["note"], "cancellation reason")
    return x

def validate_chain(records):
    require("request" in records, "request missing")
    for kind, record in records.items():
        check_record(record)
        require(record["kind"] == kind and record["task_id"] == records["request"]["task_id"], "record identity mismatch")
    r = records["request"]
    rt, deadline = timestamp(r["created_at"]), timestamp(r["expires_at"])
    c, result, review, cancel = (records.get(k) for k in ("claim", "result", "review", "cancel"))
    if c:
        require(c["actor"] == r["assignee"], "claim by wrong researcher")
        require(rt <= timestamp(c["created_at"]) < deadline, "claim outside approved time")
    if result:
        require(c and result["actor"] == r["assignee"], "result without matching claim")
        require(timestamp(c["created_at"]) <= timestamp(result["created_at"]) < deadline, "result outside approved time")
        require(all(timestamp(s["accessed_at"]) >= timestamp(c["created_at"]) for s in result["sources"]), "source access before claim")
    if review:
        require(result and result["outcome"] == "submitted", "review without submitted result")
        require(review["actor"] == r["actor"] and review["actor"] != r["assignee"], "review must be approved human, not worker")
        require(timestamp(review["created_at"]) >= timestamp(result["created_at"]), "review precedes result")
        require(review["result_sha256"] == canonical_hash(result), "review does not match exact result")
    if cancel:
        require(cancel["actor"] == r["actor"], "only request approver may cancel")
        ct = timestamp(cancel["created_at"])
        require(ct >= rt and (not c or ct >= timestamp(c["created_at"]))
                and (not result or ct >= timestamp(result["created_at"])) and not review,
                "cancellation inconsistent with history")
    return records

def location(root):
    base = root / "mailbox"
    require(not base.is_symlink(), "mailbox must not be a symlink")
    return base

def load_board(root):
    base = location(root)
    if not base.exists():
        return {}, False
    require(base.is_dir(), "mailbox must be a directory")
    stop = base / "STOP"
    stopped = stop.exists() or stop.is_symlink()
    tasks = base / "tasks"
    require(not tasks.is_symlink(), "tasks must not be a symlink")
    if not tasks.exists():
        return {}, stopped
    require(tasks.is_dir(), "tasks must be a directory")
    board = {}
    for directory in sorted(tasks.iterdir()):
        require(directory.is_dir() and not directory.is_symlink() and ID.fullmatch(directory.name), "invalid task directory")
        records = {}
        for file in sorted(directory.iterdir()):
            require(file.name in FILES.values(), "unknown task record path")
            record = check_record(read_json(file))
            require(timestamp(record["created_at"]) <= now_utc(), "persisted record time is in the future")
            require(record["task_id"] == directory.name and FILES[record["kind"]] == file.name, "record path mismatch")
            records[record["kind"]] = record
        board[directory.name] = validate_chain(records)
    return board, stopped

def status(board, stopped, now=None):
    now = now or now_utc()
    output = []
    for task, records in sorted(board.items()):
        req = records["request"]
        expired = now >= timestamp(req["expires_at"])
        not_started = now < timestamp(req["created_at"])
        next_actor = None
        if "cancel" in records:
            state = "cancelled"
        elif "review" in records:
            state = records["review"]["decision"]
        elif "result" in records:
            state = "pending_human_review" if records["result"]["outcome"] == "submitted" else "blocked"
            if state == "pending_human_review":
                next_actor = req["actor"]
        elif stopped:
            state = "stopped"
        elif not_started:
            state = "not_yet_valid"
        elif expired:
            state = "expired"
        elif "claim" in records:
            state, next_actor = "claimed", req["assignee"]
        else:
            state, next_actor = "ready", req["assignee"]
        row = {"task_id": task, "status": state, "next_actor": next_actor}
        if "result" in records:
            row["result_sha256"] = canonical_hash(records["result"])
        output.append(row)
    return output

def proposed_path(root, record, board, stopped, now=None):
    now = now or now_utc()
    check_record(record)
    task, kind = record["task_id"], record["kind"]
    chain = dict(board.get(task, {}))
    require(kind not in chain, "record already exists; do not overwrite or retry")
    require(timestamp(record["created_at"]) <= now, "record time is in the future")
    if kind == "request":
        require(not chain and not stopped, "cannot create request in stopped/nonempty mailbox")
        require(now < timestamp(record["expires_at"]), "request already expired")
    elif kind in ("claim", "result"):
        require(chain and "cancel" not in chain and "review" not in chain and not stopped, "worker blocked by stop or terminal status")
        require(now < timestamp(chain["request"]["expires_at"]), "task expired now")
    elif kind == "review":
        require("cancel" not in chain, "cancelled task cannot be reviewed")
    chain[kind] = record
    validate_chain(chain)
    return root / "mailbox" / "tasks" / task / FILES[kind]

def git(root, *args):
    proc = subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True)
    if proc.returncode:
        raise MailboxError("git " + args[0] + " failed: " + (proc.stderr or proc.stdout).strip()[:1000])
    return proc.stdout.strip()

def check_diff(root, base, head="HEAD", only_records=False):
    """Require existing mailbox records to remain immutable in a Git diff."""
    require(re.fullmatch(r"[0-9a-f]{40}", base) and (head == "HEAD" or re.fullmatch(r"[0-9a-f]{40}", head)), "expected full commit SHA")
    paths = () if only_records else ("--", "mailbox/tasks")
    raw = git(root, "diff", "--name-status", "--no-renames", base, head, *paths)
    for line in raw.splitlines():
        parts = line.split("\t")
        if only_records and parts == ["A", "mailbox/STOP"]:
            continue  # fail-closed stop; removal is a separate human governance action
        require(len(parts) == 2 and parts[0] == "A" and re.fullmatch(r"mailbox/tasks/[A-Za-z0-9][A-Za-z0-9_-]{0,79}/(?:request|claim|result|review|cancel)\.json", parts[1]), "mailbox history modified/deleted: " + line)
    return True

def append_remote(root, branch, record):
    """Dedicated mailbox branch only. No force, no retry, no reset."""
    require(re.fullmatch(r"mailbox(?:/[A-Za-z0-9_-]+)*", branch), "use a dedicated mailbox branch, never main")
    require(git(root, "branch", "--show-current") == branch, "checkout the dedicated mailbox branch")
    require(git(root, "status", "--porcelain") == "", "working tree must be clean")
    base = git(root, "rev-parse", "HEAD")
    git(root, "fetch", "--no-tags", "origin", "refs/heads/" + branch)
    require(git(root, "rev-parse", "FETCH_HEAD") == base, "remote changed; stop, refresh manually")
    board, stopped = load_board(root)
    target = proposed_path(root, record, board, stopped)
    require(not target.exists() and not target.is_symlink(), "record exists")
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("x", encoding="utf-8") as f:
        json.dump(record, f, ensure_ascii=False, indent=2)
        f.write("\n")
    # Validation again after write, before commit. Failure retains local file.
    load_board(root)
    relative = target.relative_to(root).as_posix()
    git(root, "add", "--", relative)
    require(git(root, "diff", "--cached", "--name-only") == relative, "unexpected staged change")
    git(root, "commit", "-m", f"mailbox: {record['kind']} {record['task_id']}")
    head = git(root, "rev-parse", "HEAD")
    check_diff(root, base, head)
    require(git(root, "rev-parse", "HEAD^") == base and git(root, "diff", "--name-status", "--no-renames", base, head) == "A\t" + relative, "commit contains more than the single approved record")
    # Non-force fast-forward push rejects a concurrent sibling commit.
    require(git(root, "status", "--porcelain") == "", "unexpected working tree change")
    board, stopped = load_board(root)
    if record["kind"] in ("request", "claim", "result"):
        require(not stopped and now_utc() < timestamp(board[record["task_id"]]["request"]["expires_at"]), "stop or deadline before push")
    git(root, "push", "origin", "HEAD:refs/heads/" + branch)
    git(root, "fetch", "--no-tags", "origin", "refs/heads/" + branch)
    require(git(root, "rev-parse", "FETCH_HEAD") == head, "remote advanced; do not assume this head is current")
    return {"status": "pushed", "head": head, "path": relative, "record_sha256": canonical_hash(record)}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    sub = parser.add_subparsers(dest="command", required=True)
    v = sub.add_parser("validate")
    v.add_argument("--base", help="full previous commit SHA for append-only diff")
    v.add_argument("--only-records", action="store_true", help="also reject changes outside mailbox (except adding STOP)")
    sub.add_parser("status")
    p = sub.add_parser("check")
    p.add_argument("record", type=Path)
    a = sub.add_parser("append")
    a.add_argument("--branch", required=True)
    a.add_argument("record", type=Path)
    args = parser.parse_args()
    try:
        root = args.root.resolve()
        if args.command == "append":
            output = append_remote(root, args.branch, read_json(args.record))
        else:
            board, stopped = load_board(root)
            if args.command == "validate":
                require(not args.only_records or args.base, "--only-records requires --base")
                if args.base:
                    check_diff(root, args.base, only_records=args.only_records)
                output = {"valid": True, "tasks": len(board), "stopped": stopped}
            elif args.command == "status":
                output = {"stopped": stopped, "tasks": status(board, stopped)}
            else:
                output = {"valid": True, "path": proposed_path(root, read_json(args.record), board, stopped).relative_to(root).as_posix()}
        print(json.dumps(output, ensure_ascii=False, indent=2))
        return 0
    except (MailboxError, OSError, TypeError, ValueError) as exc:
        print(json.dumps({"valid": False, "error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 1

if __name__ == "__main__":
    sys.exit(main())
