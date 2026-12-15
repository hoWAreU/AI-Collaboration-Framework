# 工作流 / Workflow

Human → Architect → Implementer → Independent Reviewer → Human。Specialist / Researcher 選用。

| 目前狀態 | 合法下一步 |
|---|---|
| proposed | approved, cancelled |
| approved | in_progress, blocked, cancelled |
| in_progress | submitted, blocked, cancelled |
| submitted | in_review, blocked, cancelled |
| in_review | accepted, changes_requested, blocked, cancelled |
| changes_requested | in_progress, blocked, cancelled |
| accepted | released, cancelled |
| blocked | resume_to（原狀態），cancelled |
| released / cancelled | terminal |

- 第一筆 history：from=null、to=proposed；其後 from 等於上一筆 to，時間 UTC 單調不減，記 actor、理由及相關 SHA。
- 人類核准、取消（包括 accepted）、發布；實作者開工和提交；審核者審查與接受／退回。blocked 可由任務參與者提出，記 blocked_reason 和進入 blocked 前的 resume_to；只有人類能恢復或取消。若有 review.decision=blocked，須對應同 revision 的 in_review → blocked 事件（同 reviewer、result SHA，事件時間不早於 review）；一般操作性 blocked 不要求 review。
- next_actor：proposed/blocked/accepted → human；approved/in_progress/changes_requested → owner.role；submitted/in_review → reviewer；released/cancelled → null。
- approval 包含 by、at、reference；核准者角色 human。比對真正授權與 GitHub 身分，不把 JSON 當認證。
- spec_ref.path、spec_ref.sha 指向固定規格；branch、pr 在提交時必填，提交記錄 result SHA，發布記 release_sha。
- 各實作 revision 依序遞增，先提交成果再記 handoff，避免 SHA 自我引用；review 對同一 task/revision/base/result，重審後才能接受。
- main 前進時比較差異，若 base 過期，停止並由人類重新核准新 base；為保留舊歷史，建立新 task 並在 notes 引用前案。任何 rebase 或實質變更造成新 result SHA 都不得沿用舊 review。
- release_sha 為實際 merge/release commit；它可以在 fast-forward 時等於 result SHA，但意義不同。合併前核對實際內容，merge 後填入實際 SHA。

## 存放位置（每份記錄為單層 JSON 檔案）

| Record | 路徑 |
|---|---|
| config | collab/config.json |
| task | collab/tasks/<task_id>.json |
| handoff | collab/handoffs/<task_id>-<revision>.json |
| review | reviews/<task_id>-<revision>.json |
| feedback | collab/feedback/<feedback_id>.json |
| policy | collab/policies/<policy_id>-<policy_version>.json |
| run | collab/runs/<run_id>.json |

reviews/ 保持獨立以便審核治理，collab/ 用於編排與證據；兩者皆受保護。檔案內 ID 才是關聯鍵。維護者透過獨立治理 PR 寫入紀錄，避免多人覆寫，合併須人類審核。

## STATUS 與量測

執行 `python scripts/validate_project.py PROJECT --status` 產生 collab/STATUS.md 的 Markdown 表（可重導向至檔案並經治理 PR 更新）。每次轉移後重新產生；以 JSON 為真實來源。
試點記錄每 task_id 的人類訊息總數、需複製貼上次數、交付耗時，對照舊流程同類任務；未量測不宣稱改善。寫作模式先核准大綱、語氣、篇幅、來源和驗收；工程模式使用分支、測試、回滾。
