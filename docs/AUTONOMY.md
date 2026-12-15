# Bounded autonomous research
預設關閉。人類另行核准 policy、時間/次數/來源/寫入上限、任務、路徑與回報位置，且完成實際排程能力驗證才啟用。結束日期須晚於開始日期；唯讀時 max_writes_per_run=0 且 allowed_paths 空陣列。
每次執行核對政策有效期、歷史 run ID 和剩餘配額、最新 repo SHA、任務及 feedback。無任務回報 no_new_task，不製造工作；依任務與事件去重。來源保留 URL、查詢時間、原始時間與時區，區分發文、事件及介面時間。證據不足標 evidence_insufficient。
僅核准路徑可寫；唯讀執行只經核准的外部通道回報。紀錄預定與實際執行時間、input SHA、來源、寫入、人工介入和能力結果。配額耗盡、到期、權限異常或驗證失敗立即停止；不自行續期。
此文件是協議，不是 scheduler，也未啟用任何排程。
