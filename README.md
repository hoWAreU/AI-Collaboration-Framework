<div align="center">

# 🪄 AI Collaboration Framework

### 一個人，一群 AI，一起把想法做出來。

**ACF · Your little AI dream team**

![Version](https://img.shields.io/badge/ACF-v1.1.0-9b87f5?style=flat-square)
![License](https://img.shields.io/badge/License-MIT-83c5be?style=flat-square)
![Workflow](https://img.shields.io/badge/Workflow-Human%20in%20the%20loop-ffb4a2?style=flat-square)

[🚀 快速開始](#quickstart) · [🧭 工作流](docs/WORKFLOW.md) · [💬 指令小抄](docs/PROMPTS.md) · [📦 專案範本](templates/project/)

</div>

---

## 認識你的 AI 小隊

> One shared workspace. Different strengths. Better teamwork.

| 夥伴（動物為暱稱） | 角色 | 專長 |
|---|---|---|
| 🧑‍🚀 You | Product Owner | 方向、核准、發布 |
| 🦉 ChatGPT | Architect / Reviewer | 規格、獨立審核 |
| 🐱 Muse | Implementer | 設計與實作 |
| 🦊 Codex | Specialist | 複雜程式與測試 |
| 🐝 Dot | Research Agent | 受限自主研究 |
| 🐙 GitHub | Shared Workspace | 規格、任務、版本、證據 |

模型中立；名稱只是範例。角色分離不等於平台帳號已分離。

## 小隊如何一起工作？

```mermaid
flowchart TD
 A["🧑‍🚀 想法"] --> B["🦉 規格"]
 B --> C{"人類核准？"}
 C -->|否| B
 C -->|是| D["🐱 實作"]
 D --> E["🦉 獨立審核"]
 E -->|退回| D
 E -->|重新授權| F["🦊 技術分流"]
 F --> E
 E -->|通過| G["🧑‍🚀 人類驗收與發布"]
 H["🐝 另行核准的限期研究"] -. 新任務提案 .-> A
```

## 它不是什麼

ACF 不是跨平台 scheduler、不會自動喚醒代理，也不是 GitHub 權限控制。V1.1 提供結構化協議、驗證器及 CI 設定；分支保護、帳號、真實核准與排程仍需獨立設定和實測。預設人工觸發、自主研究關閉。

<a id="quickstart"></a>

## 快速開始

前置條件：Git、Python 3.11+、專案 repository，以及每個代理經實測的 GitHub 讀寫權限。建立分支保護及人類審核規則後才進行正式試點。

```bash
git clone https://github.com/hoWAreU/AI-Collaboration-Framework.git acf
cd acf
git fetch --tags
# 輸入人類已核准、已審核的完整 40 字元 commit SHA
read -r -p "Approved framework commit SHA: " ACF_COMMIT
if [[ "$ACF_COMMIT" =~ ^[0-9a-f]{40}$ && "$ACF_COMMIT" != 0000000000000000000000000000000000000000 ]]; then
  git checkout --detach "$ACF_COMMIT" && git rev-parse HEAD
else
  echo "Invalid SHA; stop and obtain the approved commit."
fi
```

僅在 checkout 成功且輸出的 HEAD 與核准 SHA 一致時，將該 40 字元 SHA 寫入專案 `collab/config.json` 的 framework_commit。不要用浮動 main 或全零佔位符。若回滾 v1.0.0，舊格式必須使用對應驗證器。尚未建立的 tag 不可假定存在。發布後才可選用 tag：先執行 `git rev-parse --verify 'refs/tags/v1.1.0^{commit}'`，確認存在並與人類核准的發布 SHA 一致，再執行 `git checkout --detach v1.1.0`。發布前使用上方 SHA 方式即可。

1. 合併 [專案範本](templates/project/) 至自己的專案（不要覆寫現有契約）。
2. 填寫 SPEC、config 及角色帳號，另行核准真實任務。
3. 安裝釘版依賴並執行驗證：
   `python -m pip install -r requirements.txt`；`python scripts/validate_project.py /path/to/project --status`。
4. 在已定位 repository 的對話中，只給代理 task_id，讓它自行讀取紀錄。
5. 依 [發布清單](docs/RELEASE.md) 交由獨立審核者與人類驗收。

## 小隊工具箱

| 文件 | 用途 |
|---|---|
| [📜 AGENTS](AGENTS.md) | 共同契約 |
| [🧭 Workflow](docs/WORKFLOW.md) | 狀態、交接、STATUS |
| [🔍 Review](docs/REVIEW.md) | 驗收、技術分流 |
| [🔐 Security](docs/SECURITY.md) | 權限及保護路徑 |
| [🐝 Autonomy](docs/AUTONOMY.md) | 自主研究（預設關閉） |
| [💬 Prompts](docs/PROMPTS.md) | 指令小抄 |
| [🧱 Schemas](schemas/) | Schema 2.0.0 |
| [🎒 Templates](templates/project/) | 初始化 |
| [🧪 E2E example](docs/EXAMPLE.md) | 虛構完整紀錄鏈 |
| [✅ Validation](docs/VALIDATION.md) | 驗證與測試 |
| [📦 Migration](docs/MIGRATION.md) | V1.0 → V1.1 |
| [🚀 Release](docs/RELEASE.md) | 人類發布清單 |

## English summary

ACF is a model-neutral, human-governed protocol with versioned records, validation and bounded research. Pin a verified commit; use separate accounts and protected branches. Local validation does not authenticate claims or orchestrate external agents. Documentation uses Traditional Chinese with English technical identifiers and a short English summary here.

<div align="center">

**Made for curious humans and their AI teammates. 🐾**

[MIT License](LICENSE)

</div>
