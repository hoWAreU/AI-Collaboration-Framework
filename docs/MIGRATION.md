# 版本與遷移 / Migration

Framework 1.1.0 與 schema 2.0.0 是不同版本軸。V1.0.0 舊格式無 schema_version；新增必要欄位、改變 actor/approval 語意屬破壞性，故 Schema 升 major 2。每種 schema 有 $id；紀錄須帶 schema_version。

- 同 major 只新增選填欄位為相容（新驗證器讀舊資料）；舊 strict validator 未必接受新欄位，因此須固定同一 schema 版本。刪除、改義或新增必填欄位須升 major 並提供遷移。
- 先備份 v1 紀錄與固定 commit；在獨立遷移分支操作，保留原始證據，不覆蓋舊歷史。
- config：補 schema_version、repository、結構化 roles、實際 framework_commit；全零佔位符禁止驗證通過。
- task：將 owner/approval_ref 轉成結構化 owner/approval；只可從真實原始核准恢復 by/at/reference，不能猜時間或補造 history。新增 spec_ref、branch、pr、history、next_actor、blocked_reason/resume_to、release_sha、risk。無證據舊任務保留封存，以新 proposed task 重新核准。
- handoff/review：轉 actor/reviewer、補 review.base_sha，核對真實 commit/revision。舊自由文字帳號未知寫 unknown；不要冒充認證。
- policy/run：新增 policy_id/version、範圍、來源、配額、結構化 approval、task 連結、時間及成本；未知發布/事件時間用 null。無法恢復必要證據的 run 封存，不造假。
- 將紀錄移至 WORKFLOW 所定義的位置；feedback 新格式可選新增。保留 reviews/ 原位置。
- 用新版 validate_project 驗證，人工比對原始 PR 及核准，再由人類合併。回滾需用 V1.0 驗證器和舊資料備份，不能直接拿 v2 records 給 v1。
