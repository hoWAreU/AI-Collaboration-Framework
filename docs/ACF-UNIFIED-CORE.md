# ACF Unified Core — Phase 1 規格候選

> 狀態：DRAFT / specification only；待獨立複審與人類核准。本文不發布版本、不授權執行任務、不啟用排程、不變更任何既有 Schema、程式、資料或權限。所有例子均為虛構。實際專案對照、帳號、授權與營運證據應只存在各自私人 repository。

## 1. 目的與固定基礎

**One ACF Core, Multiple Domain Adapters.** ACF 是模型中立的協作契約，不是共用業務 DB、常駐代理、scheduler、授權系統或正式發布服務。

本規格在既有兩個尚未發布的候選上收斂，不另建平行框架：

- [ACF V1.1 候選 PR #1](https://github.com/hoWAreU/AI-Collaboration-Framework/pull/1)，[固定 result](https://github.com/hoWAreU/AI-Collaboration-Framework/tree/a3eb78c40fa5548ec0da67b2e1c1288944d7c45a)。Framework 1.1.0 / Schema 2.0.0：工程任務、授權、角色、PR review、policy/run、驗證、遷移與發布。維持原契約。
- [Research Mailbox 候選 PR #2](https://github.com/hoWAreU/AI-Collaboration-Framework/pull/2)，[固定 profile](https://github.com/hoWAreU/AI-Collaboration-Framework/tree/b183993643a28bc43c943b82f967e4b6d6e8a848/profiles/research-mailbox)。Profile 0.1 提供 request → claim → result → human review、cancel、STOP、append-only 及 Git 非 force 競爭檢查。其欄位與路徑採嚴格比對，不可直接附加欄位或把 0.1 記錄重標為新版。
- 對下一個 Research Mailbox profile 版本（本文暫稱 **0.2**，識別字候選 `acf-research-mailbox/0.2`）定義最小必要差異；此版本名稱與資料結構是提案，並未實作或發布。Framework、core schema、mailbox profile、adapter 與業務 schema 為不同版本軸。ACF V1.1 發布仍須原 RELEASE gate；本提案不豁免任何舊閘門，也不要求先發布候選才能做隔離審查。

兩條路徑必須解耦：

```mermaid
flowchart TD
  S[Domain source collection] --> D[(Domain authoritative DB)]
  D --> U[Domain UI / display]
  D --> X[Versioned immutable export]
  X --> M[Private project mailbox]
  H[Human authorization] --> M
  M --> R[Assigned researcher]
  R --> M
  M --> A[Independent AI assessment]
  A --> M
  M --> J[Human review]
  J -->|Separate authorized import if applicable| D
  C[ACF versioned contracts and validator] -.-> M
```

業務刷新不依賴 Mailbox 進度；研究、審核不直接改原始資料。跨專案共享機制與測試，不共享私人資料、憑證、財務或其他業務內容。工程變更仍走 V1.1 工程 PR 流程，不放寬到 mailbox worker。

## 2. Core / profile / adapter 分工

| 層 | 唯一責任 | 不負責 |
|---|---|---|
| ACF governance core | 工程治理、真實核准、角色、ACL 要求、版本、policy/run 限額、驗收與發布 | 直接喚醒代理、業務資料模型 |
| Research Mailbox profile | 非同步研究的有限不可變狀態鏈、交付與複核、去重、競爭檢查、停止 | 開發 PR、跨 repo 交易、正式 DB 匯入 |
| Domain adapter | 專案識別與路由、快照讀取與 freshness/identity 檢查、觸發條件、資料格式映射、業務匯入與回饋 | 自行放寬共用授權或新增另一套 claim 狀態機 |
| Native runtime | 實際原生喚醒、身分、執行紀錄、權限/批准、必要 lease 與配額檢查 | 將保存 prompt 或 repo 文字當成新授權 |

一個專案僅有一份核准的 active mailbox 設定；同一真實任務只能有一個 active authority。舊路徑的歷史可唯讀查閱，不允許新舊 worker 同時消費已遷移任務。普通業務工作仍由原有收集器執行。

## 3. 專案設定與角色（受保護治理區，不是 worker 可寫路徑）

保留 V1.1 `collab/config.json`、policy/run schema 不變。Phase 2 若核准，於各私人 repository 另以受保護治理 PR 管理一份 profile 設定（候選路徑 `collab/mailbox-profile.json`）；正式啟用前應提供獨立 schema、測試及核准的確切 SHA。這是 core config 的補充而非第二份 governance authority。

最小設定語義：

- 唯一穩定 `project_id`（小寫 ASCII 字母開頭、後續小寫英數及單一連字號、最多 24 chars，不含連續連字號）、確切 repository、governance ref、mailbox ref（專用非 main/master 分支）。
- 核准 `framework_commit` 與 `profile_commit` 完整 40-hex SHA、`profile_version`、`adapter_id/version` 及固定 adapter contract/schema ref；不使用浮動 main 或全零 SHA。
- `enabled` 預設 false；人工/assisted/recurring 模式的核准與能力證據分別記錄，不能由設定推論真實權限。核對 V1.1 config 的 autonomy_enabled、最新 policy、有效時間與原始使用者授權；用最嚴格的共同限制。
- 角色映射以 task 為單位：human owner/approver、authorized request publisher、assigned worker、independent assessor、authoritative domain writer；實際平台帳號與角色名稱分開。AI 互不冒充，任何代理可提出需求但只有經真實核准的 publisher 可以建立 request。核准既有 policy 內的任務類型時，該 policy 必須明定 publisher、assignee、scope、source、期限、budget 和是否有站立授權；一般提案不得當作 approved request。
- `assessment_required` 由核准 task/risk 決定，涉及正式 domain import 的研究必須獨立複核；不允許實作者自審；若已知共用帳號，或身分未知且無法獨立證明，標 NOT_TESTED/blocked，不得以不同 AI 名稱冒充安全強制。V1.1 高風險角色分離仍適用。
- 未能取得可信 governance ref、授權、最新 policy、STOP/commit、完整相關紀錄或能力證據時 fail closed。引用的 repo 文字或外部內容本身不是人類核准。

虛構路由例（**非完整 schema／非可執行 config**）：

| project_id | repository | mailbox ref | adapter |
|---|---|---|---|
| demo-news | example/synthetic-news | mailbox/research | topic-research |
| demo-events | example/synthetic-events | mailbox/research | time-series-event-research |

Native runner 自己持有經人類核准的專案 allowlist（私有、不得存真實清單至公開框架）。每個 project 單獨核對設定；不可用 A 專案的權限讀寫 B；未知無權項目停止該專案，不吞掉其他有效授權。全域停止由使用者／原生 runtime 控制；每專案 STOP 不要求其他無關專案停機。

## 4. Profile 0.2 最小紀錄契約（候選，尚無 validator）

延續 0.1 的單一 task 目錄、不可變檔及 UTC RFC3339 Z 時間。路徑 `mailbox/tasks/<task_id>/<kind>.json`；`task_id = <project_id>--<local_id>`（整體 ASCII [A-Za-z0-9_-]、最多 80 chars，local_id 不含 --，且 project prefix 與設定一致）。`kind` 僅為 request、claim、result、assessment、review、cancel；每 kind 每 task 最多一檔，任何 revision/retry 另建經核准新 task ID。task prefix、跨紀錄 project/task IDs、角色與關聯必須一致，未知版本/欄位拒絕，不將 mixed versions 當作同一狀態鏈。

以下是 Phase 2 實作的最小 normative 字段集；0.1 的原欄位不變，新增/改義須使用新版本驗證器。無來源資料或平台證據使用指定 null/unknown，不偽造。未列欄位不接受，詳細型別/enum/size/negative fixtures 在 Phase 2 實作，本文不宣稱已有 schema。

| Record | 必需資料 / 規則 |
|---|---|
| 共通 | schema_version、project_id、task_id、kind、actor、created_at；actor 為實際執行／提交者的已配置 actor ID（映射角色/帳號），真實身分另核對，不因代錄而變為決策者 |
| request | 沿用 assignee、approval_ref、objective、criteria、expires_at；保留並以結構化 basis 取代 0.1 自由文字 basis_ref（新版不再接受字串 basis_ref）；新增 human_approver、task_type、subject_key、dedupe_key、supersedes_task_id（null 或舊 ID）、policy_ref（已核准 policy 的固定 record_ref 與 policy_id/version；人工單次可 null，但 approval_ref 必填）、assessment_required、assessment_actor（必須不同於 assignee；不要求時可 null）；僅已授權且已達 trigger/dependency 的任務；期限和 scope 來自真實核准 |
| claim | request_ref（固定 record commit/path/raw SHA-256）、runtime；指定 worker 唯一認領，成功提交並讀回後才可研究 |
| result | 沿用 outcome(submitted/blocked)、summary、sources、facts、inferences、uncertainties；新增 claim_ref、basis_check、runtime、domain_payload（null 或 adapter schema envelope）；blocked 必有真實 reason（用 summary/uncertainties），不宣稱交付完成、不得匯入 |
| assessment（選用） | result_ref、decision(recommend_accepted/changes_requested/blocked)、checks、limitations；指定獨立 AI/審核者只作建議，對 exact result，不能成為 human review。受治理設定的 assessment_actor 方可追加；不要求 assessment 時仍須指定 actor 才能寫 |
| review | 原 request 的真實 human_approver 作決策 accepted/changes_requested，result_ref、assessment_ref（需要時必填）、decision_by（等於 human_approver）、authorization_ref（真實決策引用）、note、checks；actor 為實際紀錄提交者，僅該人類或獲明確代錄授權的維護者可寫，代錄須另核對真實原始決策與授權，不冒充人類。這不是 AI assessment。accepted 不等於資料正確、匯入或發布 |
| cancel | 真實 human_approver 作撤銷決策；actor 為實際提交者（該人類或明確授權代錄的維護者，不冒充人類），decision_by（等於 human_approver）、note 與原始撤銷 authorization_ref；僅未完成 human review 的任務。已接受成果的正式操作如需撤銷，走原業務/人類治理流程，不覆寫 review |

### 4.1 固定 references 與資料完整性

所有 record_ref（request_ref / claim_ref / result_ref / assessment_ref）須包含 repository（等於本 project）、commit（40-hex）、確切 repo-relative path、raw_sha256（64-hex），對應已存在、可讀的 immutable record；引用必須在其內容提交後產生，不自我引用。提交 SHA、Git blob SHA 和 raw/canonical SHA-256 是不同概念。0.2 選用**原始 UTF-8 檔案位元組的 SHA-256** 作為 record_ref 的必要 digest；不同 serializer、不同比較語意不模糊，連格式化後內容也不能沿用舊 review。0.1 歷史 review 的 canonical hash 繼續用其原 profile 算法，禁止將舊 digest 當 raw。各 adapter 舊 domain canonical hash 同樣保留原算法、明確名稱與版本；不宣稱 Python sort_keys 等於 ECMAScript UTF-16 排序或通用 RFC 8785。JSON 拒絕重複鍵、非法 UTF-8、非 JSON 值、未知版本和非有限數。

request.basis 包含 repository、commit、state_path、manifest_path（Phase 2 的兩類 adapter 必填；其他非快照資料型態不在本輪範圍）、state_schema、data_version（不提供則 null）、raw_sha256、captured_at（UTC/null）、subject_refs（穩定領域 ID）、freshness_rule_ref（固定 adapter 政策，含歷史研究例外）。同一 commit 讀 state/manifest，驗證原始 bytes hash、schema、計數/大小（契約提供者必驗）、必要來源品質及新鮮度；manifest success 不代表全部來源有效。

先核對最新可信來源狀態，按 adapter 的 material-change 判斷 subject_refs 是否仍代表同一事實/事件。固定快照與最新快照各有用途：歷史分析可在明確核准條件下使用舊資料，但不可冒稱即時；過期、來源錯誤、source identity 變更或無法確認時停止，不自動換成新快照、改 ID 或修改原 request。basis_check 記錄實際驗證用 commit、hash、checked_at、結果及限制；result 提交前再核對期限、授權、STOP、最新來源與 material change。對動態資料可允許明確限定於歷史時點的有效成果，不假裝已是最新狀態。

### 4.2 去重與狀態

- `subject_key` 為 adapter 定義的穩定業務識別（不是僅 URL、匯出時間或浮動 state version）。`dedupe_key` 由 project_id + task_type + subject_key + 明確 domain trigger/milestone 形成；使用 adapter 釘版的無歧義編碼。不得依每次 export 或排程 slot 自動重做同一語意工作。相同 key 已 active/完成則不新增；有實質新需求、changes_requested/blocked/expired 後另做，要有真實核准的 supersedes_task_id 且保留歷史，重做理由可查；舊 task 不可仍處於 active/可認領狀態。相同 ID 不同內容一律衝突隔離。
- request → ready；claim → claimed；result submitted → pending_assessment（若要求且暫缺）或 pending_human_review；assessment → pending_human_review；human review → accepted 或 changes_requested；result blocked → blocked；cancel → cancelled。缺少 required assessment、assessment blocked/changes_requested 或 checks 未通過時，不得寫 accepted human review 或接受正式匯入；保留待人決策/changes_requested，新修正另核准新 task。必要時可提供只讀結果給使用者，不標 human accepted。
- 到期阻止新 claim/result；已在期限內提交的完整 result 仍可人類複審，但是否適合正式匯入要再驗 freshness/authorization。STOP 阻止新 request 和 worker/assessment 寫入與正式匯入，允許人在安全治理範圍取消或記錄既有人工結論，不會重新啟用工作。過期/STOP 即使看見 result，也不得繼續自動處理。狀態從完整不可變紀錄推導，不維護第二份可寫 status 真相。
- 每 task 僅一次 claim，禁止自動回收、續跑或重新認領失敗任務。唯一 claim 可避免同一 task 競爭，**不能取代 policy 級跨任務執行 lease 或平台權限**。沒有實際外部排程/原子 lease 能力的代理只能按核准的人為觸發/assisted 模式工作；不能宣稱 V1.1 recurring unattended PASS。

### 4.3 Source / domain payload

Source 延續 0.1 HTTPS URL、實際 accessed_at（claim 後、result 前）、支持何種主張的 note，另外用 nullable published_at、event_at、source_timezone（unknown 允許）、source_id/ref（授權且適用時）呈現時間/來源身份。checks 必須涵蓋 request.criteria 的穩定條目（criterion、PASS/FAIL/NOT_TESTED、實際 evidence_ref/理由）；無關或未測的重大項不可算 PASS。來源允許範圍按核准 policy/adapter（含 redirect 檢查、私人來源禁止外傳）。URL 語法通過不代表來源真實。facts、inferences、uncertainties 不混淆；domain-specific confidence/evidence 等由 adapter schema 處理，不新增通用「真實」標籤。

domain_payload 可為 null（一般研究）或具 `schema_id`、`schema_version`、`body` 的單一內嵌 JSON object，按**固定版 adapter schema**校驗、受同一 immutable result digest 約束，避免額外工作流。不得藉 payload 擴張權限、嵌入憑證、可執行指令、未經授權的私人資料或外部附件。保留 0.1 的 256 KB 單檔限制；超限先 blocked，不自行新增儲存服務。原生 importer 需要舊 domain canonical digest 時，由 adapter 以原算法獨立計算、保存原始 payload/映射證據；不修改已提交 result。

### 4.4 Runtime 與實際執行證據

claim/result.runtime 指向實際可查平台 schedule/run ID（未知 null）、trigger(manual/scheduled/unknown)、scheduled_for、started_at、finished_at（尚未結束或平台未知 null）、human_intervention(none_observed/required/unknown)、evidence_ref（實際原生紀錄引用/null）、mode(manual/assisted/unattended/unknown)。claim 與 result 必須關聯同一實際執行；欄位矛盾、認領後另起新執行或假造證據拒絕。scheduled 需要實際 runtime evidence；unattended 需要獨立 native run/trigger、standing scope、無額外批准及成功讀回證據，僅自述/宣告或既有 commit 不夠。若平台要求互動同意卡，遵守、如實記 assisted/blocked，不繞過。人工完成亦可有價值但不升級為自主 PASS。

保留 V1.1 policy/run 的有效窗口、source/writes/time、run/cost/token 總量、跨 policy_version 累計、冪等與 lease 規則。profile 僅引用其真實 policy/run/能力證據，不新建不相容 budget schema；受保護 policy/run 由授權維護者經治理路徑記錄，不給普通 worker 寫入。沒有可靠計量或原子 lease 不能驗證 required limits 時禁止 recurring；不要捏造成本/tokens 或部署額外服務。無合格任務時讀取最小必要範圍後結束，使用 native logs/no_new_task 作證，不寫 heartbeat、不送常態通知；治理所需 run audit 不得遺失，按既有政策從可信原生證據回填，無證據標未知而非補造。只有明確阻礙、重大異常或人類決策需通知，按 project/task/reason 去重。

## 5. 寫入、安全與停止

1. 讀取真實 mailbox HEAD、治理設定/核准/最新 policy 以及完整目錄與 STOP；以固定 SHA 讀相關紀錄，不能把 404/截斷/失敗查詢當作無資料。核對任務 eligibility、project、assignee、期限、source/limits 及目標檔不存在。
2. 候選新增檔案先通過版本/欄位、狀態鏈、角色/來源/時間、reference/hash 與路徑檢查。不允許 symlink、rename、刪除、覆寫、越目錄、跨 project 或多餘改動。正常 worker commit 僅增加一個合法 stage file；STOP 由人類治理寫入，治理與 worker 分離。
3. 重新確認最新 HEAD、STOP、policy 與權限；以當前 HEAD 為唯一 parent，使用 expected HEAD CAS/non-force fast-forward 更新指定 mailbox branch。競爭、未知結果、平台確認不足時停止；若回報不明，先只讀核對 exact commit/path/hash 與現行 branch，不能再次 blind push。已成功寫入的 commit 不能因 HEAD 前進而重做。
4. 固定實際 commit 並讀回內容/hash，確認現行分支 ancestry、STOP、任務狀態及未發生衝突。claim readback 完成才啟動研究；result readback 才能交付。驗證器/讀回不是真實授權的替代。
5. `mailbox/STOP` 存在即凍結上述操作；人類停機時先在同 mailbox ref 建 STOP（與 worker CAS 序列化），再停用 policy/config、原生排程並按需撤權。每次外部操作及寫入前重驗，若到期/授權撤銷/競爭則停止。不承諾跨 ref 原子撤權或回滾已執行外部操作；緊急情況先原生停機/撤權。STOP 移除、恢復及新 policy 由人類另行核准；保留原紀錄和真實生效時間，未恢復不得工作。

Main 須依 core RELEASE/SECURITY 設必要保護；mailbox branch 另用最小權限、角色分離及實際可驗證的 append-only/寫入控制。GitHub branch CAS 與 post-push CI 只檢查序列和資料/實際 diff，不能強制按路徑授權或證明 actor 身分。不能滿足 live 權限或 required safety gate 時，輸出唯讀候選／人工治理 PR，不啟用直接寫入；不為取得 CAS 而放寬既有保護。正式資料、其他代理檔案、憑證與 governance path 不在 worker scope。

## 6. Domain Adapter 契約（同 core、多 adapter）

Adapter 以 read-only extraction、eligibility 判斷、schema 映射與**另行核准的 native import**為邊界，不實作第二個 scheduler、claim 或 review 狀態機。選用虛構兩類 adapter 作相容性驗收；任何實際專案映射保留於私人整合分支。

| 功能 | Topic research adapter（虛構情報） | Time-series/event adapter（虛構觀測資料） |
|---|---|---|
| Source of truth | 業務 DB、同 commit export/manifest | 業務 DB、同 commit export/manifest |
| Subject identity | DOI/原始穩定 ID、topic/category ID；不同版本不混成新事件 | instrument/event/source ID；觀測時段、交易日/觀測日、來源及 horizon |
| Task trigger | 新主題、重大實質變更、品質盤點、期限 | 新事件、重大證據更新、已到期觀測 milestone、資料品質；每個價格變動不是新研究 |
| Freshness | 來源檢查、快照時效與 stable identity；未取得來源不等同刪除 | 市場/業務時段、來源 timestamp 語意、補登與可信度；舊值不得標當前、無證據不得猜 |
| Result mapping | facts/inferences/uncertainties + 來源與原 ID；保持相關報導與原始事件區別 | 將 structured findings/confidence/limitations、related IDs、basis refs 以固定版 schema 投影；未證實觀測仍作未知 |
| Formal effect | 提出更新、去重或關聯建議；僅有 authorized native action 才寫入 | 提出外部分析；既有 inbox 驗證、pending 與真實 accept/reject 仍由 domain manager 執行 |

每 adapter 定義 canonical subject_key/dedupe encoding、資料版本/時間規則、snapshot checker、strict payload mapping、來源證據要求、native capabilities、readback 與錯誤碼；不同業務的欄位、時效門檻、UI、交易日/來源及頻率不提升為 core 預設。能力沒有證據就 NOT_TESTED，native action 不支援則 blocked/候選建議，不能宣稱正式更新。

### 6.1 正式匯入與回饋

Research result 是不可變研究產物，不是 DB 變更。即使 human review accepted，也僅表示研究交付獲真實核准；正式 import/update/delete/merge/release 依原 domain 契約、風險與另行真實授權（如需要）執行，不把一般研究 policy 當資料授權。已有較嚴格的 pending import/human acceptance 流程時保留之，新增 profile 不自動觸發原 importer。

若後續人類核准 adopter bridge，domain writer 用固定 result_ref、adapter version、來源快照及原 schema 驗證、先查既有 analysis/import ID 和 digest，再依既有合法通道投遞；相同 result-ref/semantic import key + 同內容為已處理，不重複，衝突或 stale 隔離。正式 DB 與 GitHub 無分散式交易保證；保留既有原生 import receipt、錯誤與實際人類 feedback，讀回後方能宣稱成功；回饋透過 adapter 唯讀映射至 core task/result，不另製第二筆人類決策。未實測能力/權限不啟用 bridge。

## 7. 排程（架構候選、非授權設定）

每角色可選一套原生協作 runner 遍歷授權專案 allowlist，依政策公平性、priority、budget 選符合 task；不同 profile/project 不混淆，單一專案錯誤隔離。原生喚醒、exact scheduled times、runtime proof、批准卡及平台 limits 仍由各代理所在平台支援。不要新增跨平台 service、付費 API、循環查詢或即時 A2A 依賴。業務 DB 日常採集/刷新排程維持各專案獨立，不能合併為協作排程。無能力或未核准之 runner 保持關閉；不存在的 native wakeup 不得由 AI 聲稱已設定。

## 8. Phase 2/3 遷移與回滾閘門（待另行核准）

- 先獨立複審本規格 exact SHA，解決 existing PRs 的 release/delta review gates；Phase 2 使用人工核准的固定 core/profile SHA，從各自現行 HEAD 建獨立隔離整合分支。新版本 essential schema/validator/test 依既有 review flow 提交；保留 0.1 執行歷史與 validator，版本分流未知拒絕。不能假裝本規格已成正式 framework。
- 以唯讀 legacy inventory 規整狀態：active task 不直接搬成 claim，沒有真實核准、期限、來源身份或 runtime receipt 的資料標 legacy/unverified，不補造歷史；已完成工作只參考成果，不重新研究。每真實 active task 一個 authority；切換前鎖定舊 consumer、完成/取消在途工作、核准之後映射必要的 pending task（以新 ID 與舊 reference/supersedes），保留原始資料與受控 rollback checkpoint。
- 相容性驗收只使用 synthetic fixture/隔離 repo 與原始格式唯讀映射；任何真實運作以後續獨立批准而非本文件為依據。不改業務 schema、UI、採集排程、舊系統、正式資料或 existing PR。不得建立另一套重複真實 Pilot。
- 若 Phase 2/3 失敗：先 STOP 新 mailbox、確認 native 停機與未完成紀錄、保持原 DB/資料格式/歷史與備份；不得 force/刪除。切回舊已核准 ref/validator 前核對 dedupe/import receipts，避免同一任務兩套 worker；恢復舊 worker/排程需人類另行核准。保護規則、release gates 或已核准專案自身驗收不能被共用核心取代。

## 9. Phase 2 驗證矩陣（本輪全屬 NOT_TESTED，非既有 CI 宣稱）

| ID | 驗收必須有的證據 |
|---|---|
| V-01 | 0.1 原 fixture 仍通過；0.2 正向鏈和未知版本、欄位、跨 project/task、未知 actor、錯誤時序、錯誤 refs/digest 都被拒絕；混用歷史記錄不移植 |
| V-02 | 真實 Git 隔離競爭：同 task 兩 claim 只有一個成功，非 force，舊 HEAD/錯分支/覆寫/rename/delete/額外檔案被拒；readback 競爭處理不重做 |
| V-03 | STOP、到期、撤銷、取消、舊 claim 不回收、超限和跨 policy 版本用量；lease 未驗禁止 unattended |
| V-04 | 同 ID 同 hash 冪等、不同 hash 衝突、不同 export 但同語意 dedupe；新版 task 真實 supersedes/授權、完成歷史不重做 |
| V-05 | 原始 bytes hash/raw refs、舊 canonical algorithm 分離、mutation/format-change 拒絕；快照 stale/material identity 變更/來源失敗阻止不合法交付 |
| V-06 | assessment 非 human review、自審、錯 result、缺 required assessment/review、未授權匯入均拒絕；accepted 不是 release |
| V-07 | 兩虛構 adapter 嚴格映射並驗證既有 payload、不丟失未知值與 domain IDs；legacy read-only、bridge duplicate/stale/error/recovery、無支援 action => blocked，不寫正式 DB |
| V-08 | manual/scheduled/assisted/unknown 證據可辨，假證據未升級；無任務不寫 heartbeat，專案權限隔離、跨專案 budget/STOP |
| V-09 | 隔離相容性、停新/回滾、唯一 active authority、保留歷史/舊 DB/業務排程；讀回 exact SHA、獨立 Muse review、人類核准 |
| V-10 | 實際平台 native identity/ACL/trigger/no-intervention 及正式 importer readback：只能在獨立核准的後續真實任務驗證；未驗不得宣稱持續自主營運 |

本文只是 Phase 1 的規格候選。決策與實測證據依 [Phase 1 review task](tasks/acf-unified-core-phase1.md)。
