# 驗證 / Validation

Python 3.11+（CI 設定 3.12）；安裝釘版依賴：

```bash
python -m pip install -r requirements.txt
python scripts/validate_examples.py
python scripts/validate_project.py /path/to/project
python scripts/validate_project.py /path/to/project --status
python -m unittest discover -s tests -v
```

- validate_project 接受任意專案根目錄，讀取 WORKFLOW 指定的 JSON 檔；可用 --as-of UTC 時間重現政策有效期驗證。
- 使用 Draft 2020-12、固定 schema_version、明確啟用自訂 date-time / URI 檢查；負向測試涵蓋非法日期和 URI。URI checker 為實用的絕對 URI 檢查而非完整 RFC 驗證器。
- 檢查結構化核准、路徑、history、跨紀錄 SHA/revision、驗收覆蓋、身分分離、policy/run 時序及配額。
- .github/workflows/validate.yml 在 PR 和 main push 執行合成 fixture 及測試；各採用專案應新增驗證自己紀錄的 CI job，並設必要 status check。
- 驗證器不驗證 GitHub 真實 commit 存在、實際 diff、核准者身分、真實來源、平台排程或權限；人工審核必須獨立查證。合成 PASS 不是實際能力驗證。
