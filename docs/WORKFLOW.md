# 工作流 / Workflow
Human → Architect → Implementer → Independent Reviewer → Human。Specialist 和 Research Agent 選用。
| 狀態 | 合法下一步 |
|---|---|
| proposed | approved, cancelled |
| approved | in_progress, blocked, cancelled |
| in_progress | submitted, blocked, cancelled |
| submitted | in_review, blocked |
| in_review | accepted, changes_requested, blocked |
| changes_requested | in_progress, blocked, cancelled |
| accepted | released, cancelled |
| blocked | approved (重新核准), cancelled |
| released / cancelled | terminal |

Human 核准、取消、發布；實作者開工和提交；獨立審核者審查與接受/退回。每次轉移記錄 actor、UTC 時間、原因與 SHA，核准引用 issue/PR comment 或明確授權紀錄。規格或 scope 變動先重新提案。
每任務一份 collab/tasks/<id>.json；交接 collab/handoffs/<id>-<revision>.json；審核 reviews/<id>-<revision>.json。任務狀態由指定維護者或序列化 PR 更新，避免同時覆寫。成果 commit 先於交接紀錄，避免自身 SHA 循環。審核固定成果 SHA；內容有變必須重審。合併前核對審核內容與實際差異一致。
寫作模式：先核准大綱、語氣、事實來源、篇幅和驗收標準，再實作、核對引用與文稿版本。工程模式：分支、測試、PR、回滾。研究模式：另見 AUTONOMY。V1 預設人工觸發，不假定代理可跨平台互相喚醒。
