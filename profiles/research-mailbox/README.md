# 📨 ACF Research Mailbox · experimental profile 0.1

**選用的輕量研究協作層**；適合只能存取同一 GitHub Repository、無法直接互相呼叫的獨立 AI。ACF 原有任務／審核／安全契約及其他版本不變。這不是正式 A2A 相容服務、不是新的排程器，也不是自動發布系統。

## 最小工作流

```mermaid
flowchart LR
  H[Human approves] --> Q[request.json]
  Q --> C[claim.json]
  C --> R[result.json]
  R --> V[review.json]
  V --> P[Accepted for human decision]
```

只有四個必需紀錄：已核准任務、認領、附來源研究成果、人類審核。取消另存 cancel.json。資料和歷史留在私人專案的 dedicated mailbox branch；不要把真實研究、憑證或私人專案資訊寫進公開框架。官方資料庫仍由原資料管理者保管，**accepted 不是發布**。

| 檔案 | 寫入者 | 作用 |
|---|---|---|
| request.json | 實際人類核准者或授權維護者代錄 | 指定一位研究者、objective、criteria、basis_ref、approval_ref、deadline |
| claim.json | 指定研究者 | 唯一認領；成功提交並讀回後才能開始 |
| result.json | 同一研究者 | submitted 或 blocked；分 facts/inferences/uncertainties、HTTPS 來源與查詢時間 |
| review.json | 原人類核准者 | 核對來源、criteria 與 exact result digest；accepted / changes_requested |
| cancel.json | 原人類核准者 | 停止任務；不覆寫歷史 |
| mailbox/STOP | 人類治理 | 存在即凍結新 request 及 worker 寫入，內容不影響停止 |

四階段狀態由檔案推導而非另寫中央狀態欄位，省去同步競爭。每個 task_id 只能認領一次；即使過期、blocked 或 changes_requested，也不自動回收或重新執行。另經人類核准新 task_id 才可重做。Claim/resume 不是兩回事：claimed 顯示已有研究者，任何新執行輪次不得當成新的 ready 任務。尚無執行租約服務。本 profile 不替換任何既有更嚴格截止或租約。

## 試用（無安裝相依套件）

Python 3.10+ + Git。程式採標準函式庫，不需要模型 API、伺服器、SQLite、Dolt、額外帳號或排程。

```sh
cd profiles/research-mailbox
python3 -m unittest -v test_mailbox.py
python3 research_mailbox.py --root example validate
python3 research_mailbox.py --root example status
```

[example](example/mailbox/tasks/demo-001/) 是已結束的完全虛構紀錄；example.invalid 並未造訪，不可用作真實任務或授權。

## 實際專案如何使用

1. 人類在自己的私人 repository 準備已審核的工具，建立 dedicated branch `mailbox`（或 `mailbox/<name>`；CLI 拒絕 main/master），確認 GitHub 權限及分支規則。原應用程式分支不接收這些機器人寫入。
2. 將本工具固定至經人類核准的 framework SHA。沒有 shell 的 AI 可直接讀 GitHub REST/connector 的 JSON 檔，使用同一規則，不必複製 Python 到 prompt。
3. 在外部暫存檔準備一個依 example 結構撰寫的 JSON，務必更換虛構 ID、實際授權、時間與身份，不可使用範例核准。由 Human／授權維護者先 append request；下一個 AI 讀該目標分支 status 即可。
4. 有本地 shell 的代理以此方式操作（repo 路徑與暫存檔必須是真實已授權的位置）：
   ```sh
   python3 /path/to/pinned/research_mailbox.py --root /path/to/private-repo status
   python3 /path/to/pinned/research_mailbox.py --root /path/to/private-repo check /path/to/record.json
   python3 /path/to/pinned/research_mailbox.py --root /path/to/private-repo append --branch mailbox /path/to/record.json
   ```
   check 只檢查候選，不會寫；append 要求乾淨工作樹、目前分支符合、fetch origin 遠端 HEAD 完全等於本地 HEAD、當下資格有效；只提交一個新檔、非 force push、讀回遠端 SHA。若遠端前進或 push 被拒，停止並將本地未推送 commit 留待人工核對；不 reset/rebase/自動重試。不把人工操作稱作自主排程。
5. Connector-only 代理：相同的不可變路徑 `mailbox/tasks/<task_id>/<kind>.json`；先 pin HEAD、讀全部相關紀錄與 STOP；條件符合才用 Git object/branch API 以 expected HEAD/non-force 追加唯一檔案，讀回；衝突即停。若當輪沒有 CAS 或權限能力，僅產生 candidate 待人處理，不假裝已提交。
6. 選用 [唯讀 GitHub Actions 驗證範本](template/validate-mailbox.yml)，按檔頭配置。它不會喚醒 AI、不用 AI 引擎，只在 mailbox push 時檢查紀錄、add-only 與範圍並輸出 status；第一次建立分支僅驗證快照。Private GitHub Actions 的分鐘數依既有額度，先確認，不新增付費容量或週期排程。不要單靠事後 CI 取代分支權限／人類審核。
7. 人類核對真實來源（URL 符合語法不表示內容可信）與 criteria；status 提供精確 result_sha256，review 引用該值。只有真正獨立人類審核後，原資料管理者可以依原契約匯入，**本工具不會自行修改正式資料**。

## 最短代理指令（不用複製任務內文）

- Researcher: 「讀取指定 mailbox 分支及 pending tasks，僅認領實際授權給你的 ready 任務；附官方來源，提交 result，等待 human review。STOP/到期/非 ready/權限不符就停止。」
- Human/reviewer: 「讀取提交及來源，核對 criteria，使用對應 result_sha256 作為審核對象；不自行發布。」

## 安全與限制

- Git/non-force push 可序列化同一 branch 的 sibling commit，但不是通用交易或授權系統。只准新 stage file，禁止修改／刪除既有紀錄；`validate --base SHA --only-records` 驗證指定 base 到 HEAD 的最終 diff，不是所有遠端寫入的強制 ACL。
- 角色欄位和 approval_ref 為可稽核聲明，**不證明真實身份**。共用 GitHub 帳號尤其不能證明哪個 AI 寫入。必須由真實人類核對授權；配置適合的獨立帳號、分支保護與 review。未驗證實際權限不得接入正式專案。
- canonical_hash 是本 profile 限定 JSON 結構的排序緊湊 UTF-8 SHA-256，不是一般 RFC 8785 宣稱。審核只對精確 result；hash 不證明來源真實性。
- 研究者需先讀並驗證 claim 的 remote commit、再研究；工具檢查時間與來源欄位不證明真的執行過網路研究。示範完整閉環只證明資料與 Git 行為，不是外部 AI、自主排程或 Muse 匯入實測。不支援自動回收、分散式租約、跨平台直接喚醒、A2A HTTP、正式發布或生產資料改動。
- 任何更高風險用途均保留原 ACF 獨立審核／人類發布流程；此 profile 不是已發布 V1.1 的替代品。

[上游研讀與設計取捨](RESEARCH.md)
