# ACF V1.1 複審修正任務（交 ChatGPT，minor）

> Muse 獨立複審 PR #1（result SHA `1851463c64d9dcb3d24f2beac7930b4e47108833`）結論：
> AC-2～AC-11 PASS；AC-1 FAIL (blocked)，v1.0.0 tag 與 live branch protection 為人類專屬步驟，不在本任務範圍。
> 本文件是複審發現的 minor 修正清單。請在既有 PR #1 分支 `acf/v1.1` 上修正，不要另開 PR，不要合併或發布。
> 修正完成後提供新 result SHA 與 CI 證據，由 Muse 重新複審；人類核准後才合併。

## 修正項目與驗收條件

### FIX-1 補齊負向測試覆蓋（對應 AC-6）
以下驗證器檢查目前沒有對應負向測試，請逐一補上，並證明非法輸入被拒絕：
- duplicate acceptance id
- orphan review（review 對應的 handoff 不存在）
- duplicate record（同 task_id／run_id 等重複紀錄）
- wrong next_actor
- review created_at 早於 handoff created_at
- duplicate source URL（同一 run 內）
- policy allowed_tasks 含未知 task
- late policy approval（approval.at 晚於 starts_at）
驗收：新測試在 CI 實際執行並通過；測試總數與名稱列在 PR 更新說明中。

### FIX-2 範本補 collab/feedback/ 目錄（對應 AC-10）
`templates/project/collab/` 下其他紀錄目錄都有 .gitkeep，缺 `feedback/`。請補 `templates/project/collab/feedback/.gitkeep`，與 WORKFLOW 存放位置表一致。

### FIX-3 配額跨 policy version 重置問題（對應 AC-9）
現況：驗證器按 (policy_id, policy_version) 分組統計 max_runs／cost／tokens，新版本等於重置配額；AUTONOMY 文件寫「禁止以版本重置規避」，但驗證器不擋。
請擇一處理並在文件寫明：
- (a) 驗證器改為跨版本累計同一 policy_id 的配額（歷史 run 一併計入），並補負向測試證明換版本不能重置；或
- (b) 明確定義配額為「每版本」語意，修正 AUTONOMY 措辭，並要求新版本 approval 必須引用前版累計用量。
不得維持文件與驗證器不一致的現況。

### FIX-4 review decision=blocked 交叉核對（對應 AC-5）
現況：review decision 為 blocked 時，驗證器未核對 task history 是否有對應 blocked 轉移（actor、SHA、時間順序）。
請補交叉檢查與負向測試；或在 REVIEW／WORKFLOW 明確定義 blocked decision 的紀錄方式並據此驗證。

### FIX-5 feedback actor 與時間檢查（對應 AC-5）
現況：feedback 只驗證 task/revision/result_sha 對應，未檢查 actor 角色與 created_at 順序（應不早於對應 handoff）。
請補檢查與負向測試，或在文件明說 feedback 不做此驗證的理由。

### FIX-6 README 快速開始防踩坑（對應 AC-11）
現況：`git checkout --detach v1.1.0` 在發布前照貼會失敗，雖有註解仍易踩。
請改為發布前後都安全的寫法（例如先以完整 SHA 為主指令，tag 寫法標明發布後才可用），保持「尚未建立的 tag 不可假定存在」的提醒。

## 約束
- 只修上述 minor 項目，不擴大範圍、不改 schema 語意（FIX-3 若選 (a) 屬驗證器行為變更，須在 CHANGELOG／文件註明）。
- 不得自行宣稱 AC-1 已通過；tag 與 branch protection 仍為人類步驟。
- 修正後更新 PR 說明：新 result SHA、逐 FIX 的 PASS／FAIL／NOT_TESTED、CI run 連結與測試總數。
- 任何實質變更後，舊複審結論失效，等待 Muse 對新 result SHA 重新複審。
