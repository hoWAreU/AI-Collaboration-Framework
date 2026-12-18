# ACF 統一協作核心 — Phase 1 獨立複審

- Scope: 只讀架構稽核後制定共用核心與適配規格；依真實人類 Phase 1 核准，**僅文件草稿**。不授權 Phase 2 或任何營運修改。
- 交付：[ACF-UNIFIED-CORE.md](../ACF-UNIFIED-CORE.md)。
- 固定基準：ACF main `ffead232a65c3b2768f96df5b841f77997bd05fd`；V1.1 candidate `a3eb78c40fa5548ec0da67b2e1c1288944d7c45a`（PR #1）；Research Mailbox candidate `b183993643a28bc43c943b82f967e4b6d6e8a848`（PR #2）。皆為參照，不表示發布。PR #1 和 #2 不得修改；本規格不解除 AC-1 人類發布閘門。
- Public docs 僅抽象契約及虛構例。禁止真實私人 repository、資料、commit、schema payload、帳號、原生排程 ID、權限證據或原始私人對話外流；現行專案的對照與 runtime 證據保留私人範圍。
- Allowed paths：僅新增 `docs/ACF-UNIFIED-CORE.md`、`docs/tasks/acf-unified-core-phase1.md`；不得改程式、CI、版本、Schema、main 或其他 repo。單一獨立分支、draft PR、不 force、不 merge、不 tag、不 release。

## 複審項目

| AC | 獨立 Muse 複審判定條件 |
|---|---|
| P1-AC1 | Core、Mailbox、adapter、native runtime 責任清楚；沒有第二套 framework、排程器或治理權威；既有兩 PR 固定參照、未被替換 |
| P1-AC2 | 任務生命週期與唯一認領、一個 active authority、dedupe/supersedes、期限/取消/STOP、CAS/讀回無矛盾；治理與 worker 隔離 |
| P1-AC3 | AI assessment 與真實 human review、正式更新/發布分開，不能自審或擴張授權；能力/身分/ACL 未驗證不升級 |
| P1-AC4 | 0.1 legacy 保留、0.2 最小候選變更可落地；raw/legacy canonical hash、fixed references、freshness、identity 及未知缺證據有明確規則；不改 core Schema 2.0.0 |
| P1-AC5 | 兩類虛構 domain adapter 只投影功能格式；保留既有正式 DB/日常刷新、domain schema 和授權；無效或不支援 action 安全阻斷 |
| P1-AC6 | 原生排程與實際 run/intervention/limits 分離；沿用跨 policy version 限額、lease；無任務靜默；不能合併業務收集排程 |
| P1-AC7 | 隔離遷移、唯一 active consumer、保留歷史、回滾與人工批准；現有營運驗收不被取代 |
| P1-AC8 | V-01～V-10 可作 Phase 2/3 驗收條件；本輪不假報 runtime、整合、schema validator 或 schedule PASS；public diff 僅虛構資料 |

## 複審回報格式

- 讀取此 task 與規格，核對 draft PR 的**實際 result SHA**、base、具體 diff；不得使用其他 SHA 的舊結論替代。
- 逐 P1-AC1～8：PASS/FAIL/NOT_TESTED，引用實際段落或差異、理由與必要修正。特別檢視 profile 0.2 欄位的最小性、時效/STOP 競爭、站立授權與人類 review 語義，以及 adapter 可落地性。
- 分別回報「規格文件是否達 Phase 1 gate」與「Phase 2/3 能否執行」；後者須另有真實人類核准與測試。若規格問題阻擋，要求修正並在新 exact SHA 重新複審。
- 本輪不實作程式、不修改任何 repository/排程、不觸發研究、不發布、不作正式資料更新。PR 保持 draft。獨立複審結果供人類決策，不代表合併授權。
