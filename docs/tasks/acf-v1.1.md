# ACF V1.1 任務規格（交 ChatGPT 實作）

> 本文件由 Muse 以獨立審核者身分，依 2026-12-15 對 V1.0.0 的審核結果整理。
> 人類（Product Owner）已核准將本規格交 ChatGPT 實作；合併與發布仍由人類決定。
> 實作完成後，由 Muse 對確切 result SHA 做獨立複審；實作者不得核准自己的成果。

## 1. 任務資訊

| 項目 | 內容 |
|---|---|
| Repository | https://github.com/hoWAreU/AI-Collaboration-Framework |
| Base branch / SHA | `main` @ `5855423ca26c0ec3b507b3dfe2d8dc90b1b51a9b`（V1.0.0，2026-12-15） |
| 目標版本 | V1.1.0 |
| 實作者 | ChatGPT（本任務中同時擔任 Architect 與 Implementer，見第 9 節獨立性要求） |
| 獨立審核者 | Muse |
| 核准／合併／發布 | 人類（Product Owner） |
| 工作方式 | 獨立分支 + PR；禁止 force-push；禁止直接改 main 後宣稱完成 |

## 2. 背景與已驗證事實

- V1.0.0 共 29 個檔案：README、AGENTS.md、docs/（6）、schemas/（6）、templates/project/、examples/、scripts/validate_examples.py。
- 審核結論：人工觸發的協作協議骨架合理且邊界誠實（明說不自動喚醒 AI、policy 不是權限控制、範例為虛構），適合低風險試點；但資料模型與強制力不足，還不是可強制執行的安全／自主協作系統。
- 已驗證：main 無 `v1.0.0` tag；examples 彼此一致（ID、SHA、revision、actor 分離、required 條件）。
- NOT_TESTED（不得在 V1.1 文件中宣稱為已實現）：各 AI 平台的 GitHub 讀寫／PR／排程能力、branch protection 實際設定、Dot 自主排程、validate_examples.py 的實際執行結果。

## 3. 目標

V1.1 把 V1.0.0 從「協議文件」提升為「可驗證的協議」：

1. 版本可定位、紀錄可分辨版本、可遷移。
2. 核准與權限邊界有強制力，不只靠自律。
3. 文件宣稱要記錄的東西，schema 都存得下。
4. 真實專案紀錄能被自動驗證（含負向案例），並有 CI 把關。
5. 減少人類編排負擔，但不假裝已自動化。

## 4. 非目標（明確排除）

- 不實作跨平台自動喚醒／自動編排；維持人工觸發預設，並在文件中繼續明說。
- 不啟用任何自主排程；autonomy 維持預設關閉。
- 不寫入任何私人專案資料、個資、憑證或真實研究紀錄；範例維持虛構並標示。
- 不移除 README 的可愛風格與角色設定；只做第 7 節 P2 的呈現改善。
- 不綁定特定模型；維持 model-neutral，角色名稱只是預設範例。

## 5. 通用約束

- 所有變更在獨立分支以 PR 提出；PR 說明須列 base SHA、變更路徑、對應本規格的 AC 編號、實測證據與已知限制。
- 不得宣稱未實際執行的測試、排程或能力驗證；未測項目標 `NOT_TESTED` 並說明原因。
- 新增或修改的紀錄格式必須能分辨版本（見 AC-2）；破壞性變更須在 CHANGELOG 與遷移說明中明示。
- 若某項需求因平台權限無法完成（例如建立 tag、設定 branch protection），標 `blocked` 並寫明需要人類執行的確切步驟，不得以文件宣稱代替。

## 6. 需求與驗收條件

### P0 — V1.1 發布必要條件（全部必須 PASS）

**AC-1 版本定位**
- `v1.0.0` tag 指向 base SHA `5855423ca26c0ec3b507b3dfe2d8dc90b1b51a9b`（若 ChatGPT 無 tag 權限，列為人類發布步驟並在 PR 中明示）。
- README 快速開始給出如何取得與固定 framework commit／tag 的確切方法，不只寫「固定 ACF commit」。

**AC-2 Schema 版本管理**
- 每種紀錄（config、task、handoff、review、policy、run，以及新增的 feedback）含 `schema_version` 欄位；每個 schema 檔含 `$id`。
- 文件寫明相容政策：同 major 內新增選填欄位為相容；刪除／改義欄位為破壞性，須升 major 並提供遷移說明。
- 驗證器拒絕全零 `framework_commit`（佔位符不得通過）。

**AC-3 核准真實性與條件約束**
- approval 改為結構化物件，至少含核准者身分、核准時間（UTC）、參照（issue／PR comment 連結或明確授權紀錄）。
- 以下組合必須驗證失敗（負向測試證明）：
  - task status 為 approved／in_progress／submitted／in_review／accepted／released 但無 approval；
  - policy `enabled: true` 但無 approval；
  - config `autonomy_enabled: true` 但不存在有效 policy（跨紀錄檢查）。
- 文件明說 approval 紀錄的信任邊界：它證明「紀錄存在」，不證明核准者身分，除非配合 GitHub 權限／CODEOWNERS 驗證；不得過度宣稱。

**AC-4 受保護路徑與 allowed_paths 語意**
- 定義 allowed_paths 語意（glob 或前綴，擇一寫明並在驗證器實作）；拒絕 `..`、絕對路徑、空字串。
- 定義受保護路徑清單，至少含：`collab/**`、`reviews/**`（或其新位置）、`AGENTS.md`、`collab/config.json`、`schemas/**`、`.github/**`。
- 實作者的 allowed_paths 不得涵蓋受保護路徑；任務紀錄、審核紀錄、代理契約的修改須經人類審核（CODEOWNERS 範例見 AC-10）。
- 負向測試：allowed_paths 含受保護路徑或 `../` 的 task 驗證失敗。

**AC-5 資料模型補齊（文件宣稱 = schema 存得下）**
- task 增加狀態轉移 history：每筆含 from／to、actor、UTC 時間、原因、相關 SHA；驗證器檢查轉移合法性（依 WORKFLOW 狀態機）。
- blocked 須有 `blocked_reason` 與可回到原狀態的機制（例如 `resume_to`）；定義誰可取消 accepted 任務。
- task 增加 `spec_ref`（規格文件與版本／SHA）、branch／PR 參照、`next_actor`（見 AC-8）。
- 新增 feedback schema 與存放路徑定義；policy 與 run 的存放路徑一併定義；`reviews/` 與 `collab/` 的位置不一致須統一或在文件說明理由（若移動，屬破壞性變更，依 AC-2 處理）。
- run 的 sources 補齊：原始發布時間、事件時間、查詢時間與時區（對應 AUTONOMY 的要求）；run 須連結 `task_id` 與 `policy_id`／policy 版本。
- released 須記錄實際發布／merge SHA，與被審 result SHA 區分；base SHA 過期（main 前進、rebase 改變 result SHA）時的處理規則寫入 WORKFLOW。

**AC-6 真實專案驗證器與 CI**
- 驗證器可驗證任意專案目錄的真實紀錄（不只寫死 examples），至少檢查：
  - schema 與 schema_version；
  - 跨紀錄一致性：task／handoff／review 的 ID、revision、base／result SHA；
  - 驗收條件覆蓋：required 條件在 review checks 中全數出現且無重複、無未知 criterion_id；handoff checks 不得在有 required 條件時為空；
  - actor 分離（實作者 ≠ 審核者，以 AC-7 的身分模型判定）；
  - allowed_paths 範圍與受保護路徑（AC-4）；
  - 狀態轉移合法性與 history 完整性（AC-5）；
  - policy／run 時序、配額與連結（AC-9）；
  - approval 條件約束（AC-3）。
- 提供負向測試集：每個檢查至少一個應失敗的案例，並證明驗證器確實拒絕。
- 新增 GitHub Actions CI，在 PR 與 main push 時執行驗證器與測試；CI 未通過不得宣稱完成。
- 相依套件釘版；date-time／uri 格式檢查須實際生效（補齊必要相依或自寫檢查），並以負向測試證明格式錯誤會被拒絕。
- 明示 Python 版本需求。

**AC-7 身分模型**
- actor／reviewer 從自由文字改為結構化身分，至少含 role、agent 名稱、平台帳號或 App 身分（無法取得時明示 unknown）。
- 文件誠實說明：若多個 AI 共用同一 GitHub 帳號寫入，稽核軌跡無法區分個體，actor 分離屬榮譽制；提供分開 bot 帳號／App 的建議做法。

### P1 — V1.1 應包含（可拆多個 PR；未完成項須在發布說明列為已知限制）

**AC-8 減少人類編排**
- 產生或定義 `collab/STATUS` index（任務、狀態、next_actor、最後更新），讓人類一眼知道輪到誰。
- 觸發指令簡化為只帶 task_id；PROMPTS 更新為代理自行查閱 STATUS 與任務紀錄，不需人類填 REPO／RESULT／ACF_COMMIT 佔位符（repo 位置由 config 或任務紀錄提供）。
- 定義試點量測方式：每任務人類訊息數與複製貼上次數，作為「減少傳話」效果的證據，不以宣稱代替數據。

**AC-9 自主研究硬化（仍預設關閉）**
- policy 增加 `policy_id`、版本、核准者、允許來源範圍、成本／用量上限；定義 max_sources／max_writes 的計數單位。
- run 記錄配額消耗；驗證器可由 run 紀錄核對 max_runs 等上限。
- 定義 lease／lock 與冪等去重鍵，避免同時執行或重複寫入；定義 stop 機制（如何停用、已啟動 run 如何停止、不自行續期）。
- config `autonomy_enabled` 與 policy `enabled` 的優先順序寫明（兩者皆 true 且 policy 有效才可執行，或等效規則）。

**AC-10 能力矩陣與專案範本補完**
- 能力驗證紀錄範本：逐代理記錄 READ／WRITE／COMMIT／PR／NETWORK／SCHEDULE 的 PASS／FAIL／NOT_TESTED、證據、驗證日期與到期／重驗條件。
- templates/project 補齊：collab 目錄結構、範例 task、停用中的範例 policy、.gitignore、branch protection 檢查清單、CODEOWNERS 範例（受保護路徑指定人類）。
- 審核獨立性分級寫入 REVIEW：高風險任務 reviewer ≠ architect；Codex 分流的移交協議（新 revision、分支所有權、整合責任、回退方式）。

### P2 — 文件與呈現

**AC-11 README 與 docs 改善**
- 保留可愛風格；標題減少 emoji 以穩定 anchor 與螢幕閱讀器體驗；角色表註明動物為暱稱。
- badge 與 VERSION 一致（自動產生或在發布檢查清單中明列同步步驟）。
- mermaid 圖修正：自主研究回流為新任務，而非接在發布之後。
- 新增：端到端範例走一遍（從想法到發布的完整紀錄鏈）、前置條件（各 AI 的 GitHub 權限開通）、「它不是什麼」提前到快速開始之前。
- 「五分鐘上手」改為有條件的估計並註明前提，或移除時間宣稱。
- 決定語言策略（中文為主／英文摘要，或雙語對照）並在各文件一致執行；docs 密段落拆為可掃讀的條列。
- CHANGELOG 更新至 1.1.0，含破壞性變更與遷移說明。

## 7. 交付物

1. V1.1 PR（可拆 P0／P1／P2 多個 PR，但 P0 必須先合併才可發布 1.1.0）。
2. 每個 PR 的 handoff 紀錄：base／result SHA、變更路徑、逐 AC 的 PASS／FAIL／NOT_TESTED 與證據（指令輸出、CI 連結、負向測試結果）、已知限制。
3. 發布檢查清單：tag、VERSION、badge、CHANGELOG 同步；人類專屬步驟（tag／branch protection 若需）逐項列明。

## 8. 審核與發布流程

1. ChatGPT 完成 PR 後通知人類，並提供 result SHA。
2. Muse 以獨立審核者身分，對確切 result SHA 逐 AC 複審（含實際 diff 與 CI／負向測試證據）；內容有實質變更須重審。
3. 人類核對審核結果、已知限制與回滾點後，決定合併與發布（tag `v1.1.0`）。
4. 回滾點：`v1.0.0` tag（base SHA）；V1.1 紀錄格式與 V1.0 不相容之處，依 AC-2 遷移說明處理。

## 9. 獨立性與誠實邊界

- 本任務中 ChatGPT 同時是框架原作者與實作者，因此 Muse 的複審與人類發布核准不可省略；ChatGPT 不得自行宣稱 V1.1 已通過審核或已發布。
- 所有能力宣稱（自動化、排程、各平台整合）以實測證據為準；未測標 NOT_TESTED。
- 若實作中發現本規格與 V1.0.0 設計意圖衝突，先提出並等待人類裁決，不得自行擴權或縮減 P0 範圍。
