# 指令小抄 / Copy-ready prompts
將 REPO、TASK、RESULT、ACF_COMMIT 換成實際值。
## 🦉 ChatGPT — 規格
> 讀取 REPO 的 AGENTS.md、SPEC.md、collab/config.json 與固定 ACF_COMMIT；依 task schema 擬定 scope、base SHA、驗收條件和風險，等待人類核准，不先實作。
## 🐱 Muse — 實作
> 直接讀取 REPO 已核准 TASK、規格及最新 feedback。只改允許路徑，提交成果 SHA、實測證據和 handoff；不自行改驗收或合併。
## 🦉 ChatGPT — 審核
> Muse 完成 TASK。直接讀取 REPO 的 RESULT、實際 diff、核准規格及 handoff，逐項獨立審核，寫 review（需授權），決定接受、退回或建議 Codex。
## 🐱 Muse — 修正
> 讀取最新 changes_requested review，修正指定範圍，提交新 SHA 與測試結果。
## 🦊 Codex — 技術分流
> 依核准 TASK、base SHA、scope 和重現步驟修復，提供測試及回滾資訊，交獨立審核。
## 🐝 Dot — 自主研究
> 依已核准且未過期 policy 核對任務、配額、來源和權限。無任務回報 no_new_task；記真實執行證據，禁止越權或自動續期。
