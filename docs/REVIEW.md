# Review & escalation
1. 讀取核准 task、base SHA、result SHA、實際 diff、交接與測試證據。
2. 逐項檢查 scope、驗收條件、引用或測試；標 PASS / FAIL / NOT_TESTED，附路徑、行號或可重現命令。
3. 所有必要條件 PASS、無 blocker/major 才能 accepted。未測必須條件不得通過。
4. changes_requested 提供缺陷、證據、修正與驗收方式；新成果 SHA 重新審核。
5. 一般 UI、內容、小型問題退回原實作者。跨模組、架構、安全、效能、CI、重大缺陷連續兩次未解等情況，建議人類授權 specialist (如 Codex)。禁止自行擴權。
6. 人類核對實際合併內容、已知限制、回滾點與版本紀錄後發布。無執行環境則如實標 NOT_TESTED。
