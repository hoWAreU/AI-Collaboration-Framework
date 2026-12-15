import copy
import json
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
from datetime import datetime, timezone
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from validate_project import Invalid, validate_project, schema_validate, read

TASK="collab/tasks/demo-001.json"
HAND="collab/handoffs/demo-001-1.json"
REV="reviews/demo-001-1.json"
CONFIG="collab/config.json"
POL="collab/policies/demo-policy-1.json"
FEED="collab/feedback/demo-feedback.json"
RUN="collab/runs/demo-run.json"
ASOF=datetime(2026,1,1,0,15,tzinfo=timezone.utc)

class TestValidation(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.root=Path(self.tmp.name)/"project"
        shutil.copytree(ROOT/"examples/project",self.root)
    def tearDown(self):
        self.tmp.cleanup()
    def edit(self,path,fn):
        file=self.root/path
        data=read(file)
        fn(data)
        file.write_text(json.dumps(data),encoding="utf-8")
    def reject(self,path,fn,pattern):
        self.edit(path,fn)
        with self.assertRaisesRegex(Invalid,pattern):
            validate_project(self.root,ASOF)
    def active_run(self):
        self.edit(POL,lambda p:p.update(enabled=True,approval={"by":read(self.root/CONFIG)["roles"]["human"],"at":p["starts_at"],"reference":"FICTIONAL-APPROVAL"}))
        self.edit(CONFIG,lambda x:x.update(autonomy_enabled=True))
        f=self.root/RUN
        f.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(ROOT/"examples/run.json",f)
    def test_valid(self): validate_project(self.root,ASOF)
    def test_valid_active_run(self): self.active_run();validate_project(self.root,ASOF)
    def test_schema_version(self): self.reject(TASK,lambda x:x.update(schema_version="1.0.0"),"schema_version")
    def test_zero_commit(self): self.reject(CONFIG,lambda x:x.update(framework_commit="0"*40),"framework_commit")
    def test_approval_statuses(self):
        for status in ("approved","in_progress","submitted","in_review","accepted","released"):
            with self.subTest(status=status):
                t=read(self.root/TASK);t.update(status=status,approval=None)
                if status!="released":t["release_sha"]=None
                with self.assertRaisesRegex(Invalid,"approval"):schema_validate("task",t)
    def test_policy_approval(self): self.reject(POL,lambda x:x.update(enabled=True),"approval")
    def test_autonomy_without_policy(self): self.reject(CONFIG,lambda x:x.update(autonomy_enabled=True),"autonomy without")
    def test_protected(self):
        for path in ("collab/","reviews/","AGENTS.md","schemas/"," .github/","COLLAB/config.json"):
            with self.subTest(path=path):
                t=read(self.root/TASK);t["allowed_paths"]=[path]
                from validate_project import scope
                with self.assertRaises(Invalid):scope(t["allowed_paths"],[])
    def test_traversal(self): self.reject(TASK,lambda x:x.update(allowed_paths=["src/../secret"]),"unsafe path")
    def test_absolute(self): self.reject(TASK,lambda x:x.update(allowed_paths=["/tmp/x"]),"unsafe path")
    def test_empty(self): self.reject(TASK,lambda x:x.update(allowed_paths=[""]),"allowed_paths")
    def test_outside_scope(self): self.reject(HAND,lambda x:x.update(changed_paths=["else.md"]),"out of scope")
    def test_protected_changed(self): self.reject(HAND,lambda x:x.update(changed_paths=[".github/x"]),"protected changed")
    def test_orphan_handoff(self): self.reject(HAND,lambda x:x.update(task_id="wrong"),"missing handoff|orphan|submission history")
    def test_revision(self): self.reject(HAND,lambda x:x.update(revision=2),"nonconsecutive")
    def test_base(self): self.reject(HAND,lambda x:x.update(base_sha="9"*40),"handoff base")
    def test_result(self): self.reject(REV,lambda x:x.update(result_sha="9"*40),"review SHA")
    def test_empty_handoff(self): self.reject(HAND,lambda x:x.update(checks=[]),"empty required")
    def test_missing_review(self): self.reject(REV,lambda x:x.update(checks=[]),"empty required|missing required")
    def test_partial_review(self):
        self.edit(TASK,lambda x:x["acceptance"].append({"id":"AC-2","description":"Another required check","required":True}))
        with self.assertRaisesRegex(Invalid,"missing required review"):validate_project(self.root,ASOF)
    def test_duplicate_review(self): self.reject(REV,lambda x:x["checks"].append({**x["checks"][0],"evidence":"duplicate"}),"duplicate/unknown")
    def test_unknown_criterion(self): self.reject(REV,lambda x:x["checks"][0].update(criterion_id="UNKNOWN"),"duplicate/unknown")
    def test_fail_required(self): self.reject(REV,lambda x:x["checks"][0].update(result="FAIL"),"required criterion failed")
    def test_self_review(self): self.reject(REV,lambda x:x["reviewer"].update(agent=read(self.root/HAND)["actor"]["agent"]),"self/shared")
    def test_shared_account(self): self.reject(REV,lambda x:x["reviewer"].update(platform_account=read(self.root/HAND)["actor"]["platform_account"]),"self/shared")
    def test_illegal_transition(self): self.reject(TASK,lambda x:x["history"][1].update(to="released"),"illegal transition")
    def test_history_chain(self): self.reject(TASK,lambda x:x["history"][2].update(**{"from":"proposed"}),"history chain")
    def test_history_missing(self): self.reject(TASK,lambda x:x["history"].pop(),"history final")
    def test_release_sha(self): self.reject(TASK,lambda x:x.update(release_sha="9"*40),"release SHA")
    def test_bad_feedback(self): self.reject(FEED,lambda x:x.update(result_sha="9"*40),"feedback")
    def test_bad_datetime(self): self.reject(TASK,lambda x:x["history"][0].update(at="2026-02-30T00:00:00Z"),"date-time")
    def test_bad_uri(self): self.reject(CONFIG,lambda x:x.update(repository="not a URI"),"uri")
    def test_policy_period(self): self.reject(POL,lambda x:x.update(ends_at=x["starts_at"]),"policy period")
    def test_run_policy(self): self.active_run();self.reject(RUN,lambda x:x.update(policy_id="unknown"),"run without")
    def test_run_time(self): self.active_run();self.reject(RUN,lambda x:x.update(finished_at="2026-01-01T00:09:00Z"),"chronology")
    def test_run_cost(self): self.active_run();self.reject(RUN,lambda x:x.update(cost_microunits=1),"cost quota")
    def test_run_count(self):
        self.active_run();self.edit(POL,lambda p:p.update(max_runs=1))
        r=read(self.root/RUN);r.update(run_id="second",idempotency_key="second")
        (self.root/"collab/runs/second.json").write_text(json.dumps(r))
        with self.assertRaisesRegex(Invalid,"run count"):validate_project(self.root,ASOF)
    def test_dedup(self):
        self.active_run();r=read(self.root/RUN);r.update(run_id="second")
        (self.root/"collab/runs/second.json").write_text(json.dumps(r))
        with self.assertRaisesRegex(Invalid,"idempotency"):validate_project(self.root,ASOF)
    def test_overlap(self):
        self.active_run();r=read(self.root/RUN);r.update(run_id="second",idempotency_key="second")
        (self.root/"collab/runs/second.json").write_text(json.dumps(r))
        with self.assertRaisesRegex(Invalid,"overlapping"):validate_project(self.root,ASOF)
    def test_run_task(self): self.active_run();self.reject(RUN,lambda x:x.update(task_id="unknown",outcome="completed"),"run task")
    def test_run_writes(self): self.active_run();self.reject(RUN,lambda x:x.update(written_paths=["x"]),"source/write quota")
    def test_run_sources(self):
        self.active_run();self.reject(RUN,lambda x:x.update(sources=[{"url":"https://unapproved.invalid/x","retrieved_at":x["started_at"],"claim":"fictional","published_at":None,"event_at":None,"source_timezone":"unknown"}]),"source host")


    def test_protected_full_task(self): self.reject(TASK,lambda x:x.update(allowed_paths=["collab/"]),"protected path")
    def test_empty_path_segment(self): self.reject(TASK,lambda x:x.update(allowed_paths=["src//"]),"unsafe path")
    def test_handoff_wrong_role(self): self.reject(HAND,lambda x:x["actor"].update(role="reviewer"),"handoff base/actor")
    def test_approval_actor(self): self.reject(TASK,lambda x:x["approval"]["by"].update(agent="Someone else",platform_account="other"),"approval mismatch")
    def test_history_revision_count(self):
        self.edit(TASK,lambda x:x["history"].__setitem__(slice(3,6),[
            *x["history"][3:5],
            {**x["history"][5],"to":"changes_requested"},
            {**x["history"][2],"from":"changes_requested","at":x["history"][5]["at"]},
            {**x["history"][3],"at":x["history"][5]["at"]},
            {**x["history"][4],"at":x["history"][5]["at"]},
            x["history"][5]
        ]))
        with self.assertRaisesRegex(Invalid,"submission history/revision count"):validate_project(self.root,ASOF)
    def test_high_risk_architect(self):
        self.edit(TASK,lambda x:x.update(risk="high"))
        self.edit(CONFIG,lambda x:x["roles"]["architect"].update(agent=read(self.root/REV)["reviewer"]["agent"]))
        with self.assertRaisesRegex(Invalid,"high-risk architect"):validate_project(self.root,ASOF)
    def test_blocked_requires_reason(self):
        t=read(self.root/TASK);t.update(status="blocked",release_sha=None,blocked_reason=None,resume_to="in_progress")
        with self.assertRaisesRegex(Invalid,"blocked_reason"):schema_validate("task",t)
    def test_blocked_resume(self):
        def mutate(t):
            h=t["history"]; t.update(status="in_progress",release_sha=None,branch=None,pr=None,next_actor="implementer")
            t["history"]=h[:3]+[
                {**h[2],"from":"in_progress","to":"blocked"},
                {**h[2],"from":"blocked","to":"in_progress","actor":t["approval"]["by"]}
            ]
        self.edit(TASK,mutate)
        for file in (HAND,REV,FEED):(self.root/file).unlink()
        validate_project(self.root,ASOF)
    def test_policy_source_limit(self):
        self.active_run();self.edit(POL,lambda p:p.update(max_sources_per_run=1))
        self.reject(RUN,lambda x:x.update(sources=[{"url":f"https://example.org/{i}","retrieved_at":x["started_at"],"claim":"fictional","published_at":None,"event_at":None,"source_timezone":"unknown"} for i in range(2)]),"source/write quota")
    def test_run_token_limit(self): self.active_run();self.reject(RUN,lambda x:x.update(tokens=1),"token quota")
    def test_run_duration_limit(self):
        self.active_run()
        self.reject(RUN,lambda x:x.update(finished_at="2026-01-01T00:22:00Z"),"time quota")
    def test_cross_policy_version_overlap(self):
        self.active_run();p=read(self.root/POL);p["policy_version"]=2
        (self.root/"collab/policies/demo-policy-2.json").write_text(json.dumps(p))
        r=read(self.root/RUN);r.update(run_id="second",policy_version=2,idempotency_key="second")
        (self.root/"collab/runs/second.json").write_text(json.dumps(r))
        with self.assertRaisesRegex(Invalid,"overlapping policy versions"):validate_project(self.root,ASOF)

if __name__=="__main__":unittest.main()
