"""Synthetic tests, including actual local Git push contention. No AI API."""
import json
import subprocess
import tempfile
import unittest
from datetime import timedelta
from pathlib import Path
from research_mailbox import (VERSION, MailboxError, append_remote, canonical_hash, check_diff,
                     load_board, now_utc, proposed_path, status, timestamp, validate_chain)

def reltime(delta):
    return (now_utc()+delta).isoformat().replace("+00:00", "Z")

def fixture():
    issued=reltime(timedelta(minutes=-10))
    claimed=reltime(timedelta(minutes=-8))
    result_at=reltime(timedelta(minutes=-5))
    reviewed=reltime(timedelta(minutes=-2))
    common={"schema_version":VERSION,"task_id":"demo-001"}
    request=dict(common,kind="request",actor="human-owner",created_at=issued,
                 assignee="research-agent",approval_ref="SYNTHETIC only",
                 objective="Verify fictional example.",criteria=["Traceable evidence"],basis_ref="demo:1",
                 expires_at=reltime(timedelta(minutes=30)))
    claim=dict(common,kind="claim",actor="research-agent",created_at=claimed)
    result=dict(common,kind="result",actor="research-agent",created_at=result_at,
                outcome="submitted",summary="Synthetic result",facts=["Synthetic"],inferences=[],
                uncertainties=["No real claim"],
                sources=[{"url":"https://example.invalid/demo","accessed_at":claimed,"note":"Fictional URL, never fetched"}])
    review=dict(common,kind="review",actor="human-owner",created_at=reviewed,
                decision="accepted",result_sha256=canonical_hash(result),note="Synthetic decision")
    return {"request":request,"claim":claim,"result":result,"review":review}

def write(root, record):
    p=root/"mailbox"/"tasks"/record["task_id"]/(record["kind"]+".json")
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(record,ensure_ascii=False),encoding="utf8")
    return p

def g(root,*args,ok=True):
    p=subprocess.run(["git","-C",str(root),*args],capture_output=True,text=True)
    if ok and p.returncode:
        raise AssertionError(p.stderr or p.stdout)
    return p

class Tests(unittest.TestCase):
    def setUp(self):
        self.d=tempfile.TemporaryDirectory()
        self.root=Path(self.d.name)
        self.f=fixture()
    def tearDown(self):
        self.d.cleanup()
    def add(self,*kinds):
        for kind in kinds:
            write(self.root,self.f[kind])
    def test_chain(self):
        for kinds,state in [(("request",),"ready"),(("request","claim"),"claimed"),
                            (("request","claim","result"),"pending_human_review"),
                            (("request","claim","result","review"),"accepted")]:
            self.add(*kinds)
            board,stopped=load_board(self.root)
            self.assertEqual(status(board,stopped)[0]["status"],state)
        self.assertEqual(status(board,stopped)[0]["result_sha256"],canonical_hash(self.f["result"]))
    def test_no_request(self):
        with self.assertRaisesRegex(MailboxError,"request missing"):
            self.add("claim");load_board(self.root)
    def test_unapproved(self):
        self.f["request"]["approval_ref"]=""
        self.add("request")
        with self.assertRaisesRegex(MailboxError,"approval_ref"):load_board(self.root)
    def test_wrong_actor(self):
        self.f["claim"]["actor"]="another-agent"
        self.add("request","claim")
        with self.assertRaisesRegex(MailboxError,"wrong researcher"):load_board(self.root)
    def test_duplicate_claim(self):
        self.add("request","claim")
        b,s=load_board(self.root)
        with self.assertRaisesRegex(MailboxError,"already exists"):proposed_path(self.root,self.f["claim"],b,s)
    def test_expired_now(self):
        self.add("request")
        b,s=load_board(self.root)
        at=timestamp(self.f["request"]["expires_at"])+timedelta(seconds=1)
        self.assertEqual(status(b,s,at)[0]["status"],"expired")
        with self.assertRaisesRegex(MailboxError,"expired"):proposed_path(self.root,self.f["claim"],b,s,at)
    def test_stop_even_invalid(self):
        self.add("request")
        (self.root/"mailbox"/"STOP").write_text("anything")
        b,s=load_board(self.root)
        self.assertTrue(s)
        self.assertEqual(status(b,s)[0]["status"],"stopped")
        with self.assertRaisesRegex(MailboxError,"stop"):proposed_path(self.root,self.f["claim"],b,s)
    def test_missing_sources(self):
        self.f["result"]["sources"]=[]
        self.add("request","claim","result")
        with self.assertRaisesRegex(MailboxError,"needs at least one"):load_board(self.root)
    def test_blocked_not_accepted(self):
        self.f["result"]["outcome"]="blocked"
        self.f["result"]["sources"]=[]
        self.add("request","claim","result")
        b,s=load_board(self.root)
        self.assertEqual(status(b,s)[0]["status"],"blocked")
        with self.assertRaisesRegex(MailboxError,"without submitted"):proposed_path(self.root,self.f["review"],b,s)
    def test_duplicate_source(self):
        self.f["result"]["sources"]*=2
        self.add("request","claim","result")
        with self.assertRaisesRegex(MailboxError,"duplicate source"):load_board(self.root)
    def test_bad_url(self):
        self.f["result"]["sources"][0]["url"]="file:///secret"
        self.add("request","claim","result")
        with self.assertRaisesRegex(MailboxError,"HTTPS URL"):load_board(self.root)
    def test_self_review(self):
        self.f["review"]["actor"]="research-agent"
        self.add("request","claim","result","review")
        with self.assertRaisesRegex(MailboxError,"approved human"):load_board(self.root)
    def test_review_result_changed(self):
        self.f["result"]["summary"]="changed"
        self.add("request","claim","result","review")
        with self.assertRaisesRegex(MailboxError,"exact result"):load_board(self.root)
    def test_source_before_claim(self):
        self.f["result"]["sources"][0]["accessed_at"]=self.f["request"]["created_at"]
        self.add("request","claim","result")
        with self.assertRaisesRegex(MailboxError,"before claim"):load_board(self.root)
    def test_duplicate_json_key(self):
        p=write(self.root,self.f["request"])
        p.write_text(p.read_text().replace('"kind": "request"', '"kind": "claim", "kind": "request"'))
        with self.assertRaisesRegex(MailboxError,"duplicate JSON key"):load_board(self.root)
    def test_path_mismatch(self):
        p=write(self.root,self.f["request"])
        p.rename(p.with_name("claim.json"))
        with self.assertRaisesRegex(MailboxError,"path mismatch"):load_board(self.root)
    def test_cancel(self):
        self.add("request","claim")
        cancel=dict(self.f["claim"],kind="cancel",actor="human-owner",created_at=reltime(timedelta(minutes=-6)),note="stop")
        write(self.root,cancel)
        b,s=load_board(self.root)
        self.assertEqual(status(b,s)[0]["status"],"cancelled")
        with self.assertRaisesRegex(MailboxError,"terminal"):proposed_path(self.root,self.f["result"],b,s)
    def test_future(self):
        self.add("request")
        b,s=load_board(self.root)
        self.f["claim"]["created_at"]=reltime(timedelta(minutes=1))
        with self.assertRaisesRegex(MailboxError,"future"):proposed_path(self.root,self.f["claim"],b,s)
    def test_existing_future_record_rejected(self):
        self.f["claim"]["created_at"]=reltime(timedelta(minutes=1))
        self.add("request","claim")
        with self.assertRaisesRegex(MailboxError,"persisted record time"):load_board(self.root)
    def test_immutable_diff(self):
        g(self.root,"init","-b","mailbox")
        g(self.root,"config","user.name","Synthetic")
        g(self.root,"config","user.email","synthetic@example.invalid")
        self.add("request")
        g(self.root,"add",".");g(self.root,"commit","-m","request")
        base=g(self.root,"rev-parse","HEAD").stdout.strip()
        self.f["request"]["objective"]="changed"
        self.add("request")
        g(self.root,"add",".");g(self.root,"commit","-m","invalid edit")
        with self.assertRaisesRegex(MailboxError,"modified/deleted"):check_diff(self.root,base)
    def test_real_git_claim_conflict_and_closed_loop(self):
        remote=self.root/"remote.git"
        g(self.root,"init","--bare",str(remote))
        first=self.root/"first";second=self.root/"second"
        g(self.root,"clone",str(remote),str(first))
        g(first,"switch","-c","mailbox")
        for k,v in (("user.name","Synthetic"),("user.email","synthetic@example.invalid")):g(first,"config",k,v)
        (first/"README.md").write_text("Synthetic private task fixture")
        g(first,"add",".");g(first,"commit","-m","init")
        g(first,"push","origin","HEAD:refs/heads/mailbox")
        self.assertEqual(append_remote(first,"mailbox",self.f["request"])["status"],"pushed")
        g(self.root,"clone","-b","mailbox",str(remote),str(second))
        for k,v in (("user.name","Synthetic"),("user.email","synthetic@example.invalid")):g(second,"config",k,v)
        before=g(first,"rev-parse","HEAD").stdout.strip()
        self.assertEqual(g(second,"rev-parse","HEAD").stdout.strip(),before)
        winner=append_remote(first,"mailbox",self.f["claim"])
        with self.assertRaisesRegex(MailboxError,"remote changed"):
            append_remote(second,"mailbox",self.f["claim"])
        # Exercise server's actual non-force rejection even if a stale writer
        # builds a sibling commit, independent of the client's early check.
        write(second,self.f["claim"]);g(second,"add",".");g(second,"commit","-m","contending claim")
        push=g(second,"push","origin","HEAD:refs/heads/mailbox",ok=False)
        self.assertNotEqual(push.returncode,0)
        self.assertEqual(g(first,"rev-parse","HEAD").stdout.strip(),winner["head"])
        result=append_remote(first,"mailbox",self.f["result"])
        self.assertEqual(result["record_sha256"],canonical_hash(self.f["result"]))
        append_remote(first,"mailbox",self.f["review"])
        b,s=load_board(first)
        self.assertEqual(status(b,s)[0]["status"],"accepted")
        self.assertTrue(check_diff(first,before,only_records=True))
        (first/"README.md").write_text("unrelated edit")
        g(first,"add",".");g(first,"commit","-m","unrelated")
        with self.assertRaisesRegex(MailboxError,"modified/deleted"):check_diff(first,before,only_records=True)
    def test_main_refused(self):
        with self.assertRaisesRegex(MailboxError,"dedicated mailbox"):append_remote(self.root,"main",self.f["request"])

if __name__=="__main__":
    unittest.main(verbosity=2)
