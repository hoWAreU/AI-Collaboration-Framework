# 端到端虛構案例 / Example

以下均為合成資料，沒有真實專案、核准、測試或發布。
1. 人類想要 welcome.md，architect 提出 demo-001。見 examples/project/collab/tasks/demo-001.json 的 history 第一筆及 acceptance。
2. 人類核准、實作者開工並提交 result SHA 222…，記 collab/handoffs/demo-001-1.json。
3. 獨立 reviewer 核對 AC-1、結果 SHA、base SHA，記 reviews/demo-001-1.json 及 collab/feedback/demo-feedback.json。
4. 人類發布，記 release_sha 333…，history 終點為 released。實際使用須核對 GitHub merge SHA。
5. 執行 python scripts/validate_project.py examples/project --status 查看鏈。policy 停用，無真實研究。
