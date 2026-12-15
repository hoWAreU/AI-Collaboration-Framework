# 指令小抄 / Prompts

先在對話或連線工作區定位 repository 並實測存取。代理由 collab/config.json 取得 repo 與固定 ACF commit；讀取 JSON、STATUS（若存在）及最新 feedback，不必每次人類貼 SHA。將 TASK_ID 換成實際 ID。

- 🦉 規格：依 ACF 規劃 TASK_ID，等待核准。
- 🐱 實作：執行已核准 TASK_ID，核對 scope 並提交 handoff。
- 🦉 審核：獨立審核 TASK_ID 最新 revision、實際 PR/result SHA 與測試；不得自審。
- 🐱 修正：讀取 TASK_ID 最新 feedback，修正後提交新 revision。
- 🦊 技術分流：執行重新核准的 TASK_ID，依移交與回滾規格。
- 🐝 研究：讀取已核准 TASK_ID 和有效 policy，配額內執行；無任務回報 no_new_task。

若無法定位 repository、task、核准、commit 或權限，回報 blocked，不能猜測。
