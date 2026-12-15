# 限期自主研究 / Autonomy

- 預設關閉。只有 config.autonomy_enabled 與最新 policy.enabled 同為 true、有真實人類核准、UTC 時間在有效期內且能力實測通過才可開始。任一為 false/過期即拒絕新執行。
- Policy 以 policy_id、policy_version 識別；保留舊版本以核對歷史 runs。停止時新增停用版本、關閉 config、取消平台排程並撤銷必要寫權限；已啟動 run 每次外部操作/寫入前重新查 stop 狀態，立即停止、回報。不得自行續期。
- 預定、開始、結束及 source 查詢時間以 UTC 記錄；原始發布與事件時間可用原始 offset 或 null（未知），source_timezone 保留原始時區/unknown。區分發文、事件與介面時間，證據不足標 evidence_insufficient。
- 每 run 記 policy ID/version、task ID（無新任務、blocked、expired 可 null）、input SHA、idempotency_key、來源、寫入、成本 microunits（專案約定同一貨幣/計量單位）、tokens、人工介入及能力結果。
- max_sources_per_run 為不同 URL 數；max_writes_per_run 為不同寫入檔案路徑數，不能用重複寫同一路徑規避操作配額（外部執行端每次寫入前另做檢查）。總次數、成本與 tokens 按同一 policy_id 跨版本累計：對每個 enabled 版本，其上限須涵蓋該版及所有較低版本的歷史 run（即使該版尚無 run）；新版本不重置用量。提高上限須另行取得真實人類核准，降低上限不得低於已用量。停用版本僅為停止紀錄，不重新授權或清除歷史配額；其後重新啟用仍計入歷史用量。每次執行的時間、來源、寫入等單次限制仍依該 run 的固定 policy version 核對。
- allowed_source_hosts 精確 hostname allowlist；每次查詢與 redirect 均須執行端確認，驗證器只能檢查紀錄 URL。唯讀時 max_writes_per_run=0 且 allowed_paths=[]。
- 每次啟動用外部 scheduler/原子儲存取得 policy_id lease（含 owner/run_id、expiry、heartbeat）；取得失敗不執行。冪等鍵由 policy_id + 任務/事件/排程 slot 確定，持久化後再操作；重試先查鍵及已寫成果。釋放 lease 或到期，禁止重疊與重複寫入。驗證器只能事後檢查重疊/重複，非即時 lock。
- 無新任務回報 no_new_task，不製造工作；唯讀透過核准通道回報，不在 repository 寫 run（由維護者另行記錄）。
- 保留實際執行證據；停用後的歷史 run 仍可驗證。CI 不會執行任何排程、租約或外部研究。
