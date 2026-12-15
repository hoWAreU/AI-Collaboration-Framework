# 發布檢查清單 / Release

- [ ] V1.0.0 回滾 tag：核對 `git rev-parse v1.0.0^{commit}` 等於 5855423ca26c0ec3b507b3dfe2d8dc90b1b51a9b。若不存在，由人類在有權限的 clone 執行 `git tag v1.0.0 5855423ca26c0ec3b507b3dfe2d8dc90b1b51a9b`、`git push origin refs/tags/v1.0.0`；不得覆寫不符 tag。
- [ ] VERSION、README badge、CHANGELOG 同步 1.1.0；schema 2.0.0 與 MIGRATION 已核對。
- [ ] P0 AC-1～AC-7 全 PASS，PR CI 實際成功；任何 FAIL/NOT_TESTED/blocked 禁止發布。P1/P2 未完成明列限制。
- [ ] Muse 對 exact result SHA 獨立複審（不得自審）；人類核對實際差異、回滾與權限。
- [ ] GitHub Settings → Rules → Rulesets（或 Branches）：保護 main，要求 PR、至少一個獨立人類審核、CODEOWNERS review、dismiss stale reviews、required ACF validation / validate check、禁止 force push/bypass。確認實際規則生效。
- [ ] 人類合併 PR；核對 main 實際 merge SHA 與 CI；核准後 `git fetch origin main`、`git tag v1.1.0 <實際核准merge SHA>`、`git push origin refs/tags/v1.1.0`。不在實作分支先標發布 tag。
- [ ] 自主研究預設關閉，未啟用 scheduler。
