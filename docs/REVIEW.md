# 審核與分流 / Review

1. 讀取已核准 task、spec_ref、base/result SHA、實際 PR diff、handoff 及測試。
2. 逐 AC 記 PASS/FAIL/NOT_TESTED、可重現證據；required 全出現且 PASS、無 major/blocker 才可 accepted。
3. 每 revision 的 reviewer 必須不同於 implementer；相同 agent 名稱或已知平台帳號拒絕。high risk 再要求 reviewer 與 config architect 分離；身分未知需人工補證。
4. 退回時以 findings 指明證據、修正方式；feedback 連結 task/revision/result。feedback.created_at 不得早於 handoff.created_at；accepted／changes_requested／blocked 的回饋只允許 human 或 reviewer 角色，note 可由任一合法角色留下（不代表核准）。新結果需重審。
   - review.decision=blocked 必須對應同 revision 的 in_review → blocked 歷史事件，actor 為同一 reviewer、SHA 為 result_sha，且 review.created_at ≤ transition.at。一般操作性 blocked 可以不產生 review；若同 revision 恢復審核後更新 decision，須經治理 PR 保存舊 review 與歷史證據。
5. 一般 UI、內容與小型缺陷退回原實作者；跨模組、架構、安全、效能、CI 或重大問題反覆未解，建議人類核准 specialist。
6. 技術分流：建立新核准 task（或重新授權新 revision，若 owner/base 變動則必須新 task），記原 task/revision/SHA、分支所有權、整合責任、回退 commit；新實作者不得自審。
7. 人類驗收實際差異、CI、獨立審核、權限與回滾點後才合併發布。沒有執行環境就標 NOT_TESTED。
