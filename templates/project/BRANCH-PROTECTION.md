# 人類設定清單
- [ ] 替換 CODEOWNERS.example 的人類帳號後改名。
- [ ] GitHub Settings → Rules → Rulesets / Branches：要求 main PR、獨立審核、CODEOWNERS review、必要 CI、dismiss stale approvals、禁止 bypass/force-push。
- [ ] 驗證無權代理不能直接寫 main，未通過 CI 或未審核 PR 不能合併。
- [ ] 採用專案 CI 執行固定 ACF 版本的 validate_project.py 對本專案紀錄驗證。
