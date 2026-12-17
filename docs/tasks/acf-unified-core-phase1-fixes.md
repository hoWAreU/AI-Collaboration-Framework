# ACF Unified Core Phase 1 — 複審修正任務

- 授權：真實人類於 2026-12-17 核准依 Muse 獨立複審建議修正 Phase 1 規格。**僅修正文件**；不合併、不發布、不進入 Phase 2、不修改任何正式營運環境。
- 目標：在既有 draft PR #3（branch `docs/acf-unified-core-phase1`，目前 result SHA `6170374fc9f0f5a84e80ef532ac4a182f571bdae`）上追加修正 commit，提交新 Result SHA 供 Muse 重新獨立複審。不另開 PR、不 force、不改 PR #1／#2、不改 main 其他檔案。
- Allowed paths：僅修改 `docs/ACF-UNIFIED-CORE.md`（必要時同步 `docs/tasks/acf-unified-core-phase1.md` 的複審條件文字）。不得新增程式、Schema、CI 或版本變更。

## FIX-A：跨 Run 的 Task Session 機制

現行規格 §4.4 要求 claim 與 result 關聯「同一實際執行」、認領後另起新執行即拒絕，與 mailbox 非同步本意衝突（研究者可能一次排程認領、跨多次原生 run 研究、之後才交 result）。修正要求：

1. 定義 **Task Session**：同一 task 的 claim → result（及 assessment）構成一個跨 Run 的任務 session；session 由 task_id 與 claim_ref 唯一識別，不綁單一原生 run。
2. claim 與 result 各自記錄自己的 runtime 證據（claim_run_ref／result_run_ref 語義，欄位命名由實作者定但須明確）：兩者可以是不同原生 run；每次 run 的 trigger、scheduled_for、started_at／finished_at、human_intervention、evidence_ref、mode 分別如實記錄，不合併、不回填。
3. 連續性條件取代「同一執行」：同一 assignee、claim 已成功提交並讀回後才開始研究、result 在期限內、期間 STOP／授權撤銷／到期即停止、source accessed_at 仍須在 claim 後 result 前。任一條件不符或證據矛盾即拒絕／blocked。
4. 明確禁止事項不變：不得重新認領、不得自動回收或續跑失敗任務、不得把新 run 當成新 ready 任務、不得假造 runtime 證據；scheduled／unattended 的證據標準不降低（unattended 仍須獨立 native run/trigger、standing scope、無額外批准、成功讀回；互動同意卡如實記 assisted/blocked）。
5. 同步更新 §4.2 狀態、§5 寫入流程與 §9 V-08 驗證條件，使跨 Run session 的正向案例與負向案例（錯 assignee 跨 run、claim 未讀回就研究、STOP 後跨 run 續作、證據矛盾）都可驗收。

## FIX-B：明確區分審核狀態

現行 §4.2 狀態鏈把所有 assessment 結果都導向 pending_human_review，但 assessment decision=blocked／changes_requested 時又禁止 accepted，狀態顯示會誤導。修正要求：

1. 推導狀態至少區分：
   - `pending_assessment`：要求 assessment 且尚未提交；
   - `pending_human_review`：result submitted，且（不要求 assessment 或 assessment 為 recommend_accepted 且 checks 通過），可由真實 human_approver 作 accepted／changes_requested 決策；
   - `pending_human_decision`：assessment blocked／changes_requested、checks 未通過或證據不足，等待人類處置（changes_requested、取消、或另核准新 task），**不得**在此狀態寫 accepted human review 或接受正式匯入；
   - `blocked`（result blocked）、`accepted`、`changes_requested`、`cancelled`、`expired`、`stopped` 維持既有語義並與上列不重疊。
2. 明確每個狀態的進入條件、next_actor、允許的下一步寫入與禁止事項；狀態仍由完整不可變紀錄推導，不新增可寫 status 真相。
3. STOP／到期與上述狀態的交互寫清楚：STOP 阻止 worker/assessment 寫入與正式匯入，人類仍可在治理範圍取消或記錄既有結論；pending_human_decision 在 STOP 下不得被自動推進。
4. 同步更新 §4.2、§4.3 checks 段落與 §9 V-06 驗證條件，涵蓋三種 assessment decision 的狀態推導與 accepted 禁止案例。

## 交付與複審

- 修正後在 PR #3 說明更新：新 Result SHA、變更檔案清單、FIX-A／FIX-B 自評與對應段落；維持 draft。
- Muse 將依 P1-AC1～AC8 對新 exact SHA 重新獨立複審；舊 SHA 結論不沿用。
- PR #2 差異補審（`07228395 → b1839936`）已由 Muse 於 2026-12-17 完成：PASS，兩項 minor（範本 workflow `mailbox/**` 觸發、CI push 觸發含 main＋paths）已修正，新 head 兩個 CI test job success，其餘檔案未變。此結果供規格固定參照引用，不需實作者處理。
- 本任務不授權 Phase 2 實作、合併、發布、排程啟用或任何私人專案修改；Phase 2 仍須真實人類另行核准。
