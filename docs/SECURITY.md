# 安全與權限 / Security

- 公開框架與私人專案分離。公開前核對差異、附件、log 和歷史；禁止提交憑證、個資、私人研究。洩漏時立即撤銷或輪替憑證，再評估清理歷史。
- allowed_paths 是 repo-relative POSIX 路徑：無尾斜線為**精確檔案**，有尾斜線為目錄前綴（含所有後代）。不支援 glob。以不分大小寫比對，拒絕空白、絕對路徑、反斜線、磁碟機、空段、.、..、glob 特殊字元。changed_paths 必須為檔案路徑。
- 受保護：collab/、reviews/、AGENTS.md、schemas/、.github/（包括 collab/config.json 與後代）。一般 task/policy 不得包含、覆蓋或寫入上述位置。治理更新（紀錄、契約、schema、CI）需另行人類核准、指定維護者與獨立審核，不作為普通實作 scope。
- 驗證器檢查宣告的路徑與紀錄；真實 PR diff、symlink、rename、刪除以及 GitHub 權限需人類/CI 額外核對。不能將紀錄檢查當真正存取控制。
- approval 是核准紀錄存在的證據，不證明核准者身分；人工核對 reference 指向原始核准，並用 GitHub 帳號、CODEOWNERS 與必需審核強制執行。
- actor/reviewer 包含 role、agent、platform_account（不知道寫 unknown）。相同 agent 名稱或已知共用帳號視為相同身分而拒絕自審；unknown 僅能做名義分離。若多 AI 共享 GitHub 帳號，稽核無法辨別個體，實際分離仍是榮譽制，建議分開 bot 帳號或 GitHub App。
- 使用最小權限、受保護 main、必要 CI、過期審核撤銷及禁止 bypass/force-push。範本 CODEOWNERS 必須替換成有寫入權限的人類帳號並實際設定。能力矩陣不是權限證明，失效後重驗。
