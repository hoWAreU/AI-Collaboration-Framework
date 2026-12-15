<div align="center">

# 🪄 AI Collaboration Framework

### 一個人，一群 AI，一起把想法做出來。

**ACF · Your little AI dream team**

![Version](https://img.shields.io/badge/ACF-v1.0.0-9b87f5?style=flat-square)
![License](https://img.shields.io/badge/License-MIT-83c5be?style=flat-square)
![Workflow](https://img.shields.io/badge/Workflow-Human%20in%20the%20loop-ffb4a2?style=flat-square)

[🚀 快速開始](#-五分鐘上手) · [🧭 工作流](docs/WORKFLOW.md) · [💬 指令小抄](docs/PROMPTS.md) · [📦 專案範本](templates/project/)

</div>

---

## 🌱 不必一個人指揮所有 AI

你只需要決定方向；AI 小隊各司其職，把規格、成果與審核留在 GitHub。少一點複製貼上，多一點真正的進度。

> **One shared workspace. Different strengths. Better teamwork.**

## 🐾 認識你的 AI 小隊

| 夥伴 | 角色 | 專長 |
| :--- | :--- | :--- |
| 🧑‍🚀 **You** | Product Owner | 想法、方向、核准、發布 |
| 🦉 **ChatGPT** | Architect / Reviewer | 規格、架構、獨立審核 |
| 🐱 **Muse** | Implementer | UI、內容、功能實作 |
| 🦊 **Codex** | Specialist | 複雜程式、除錯、測試 |
| 🐝 **Dot** | Research Agent | 受限自主研究、來源查證 |
| 🐙 **GitHub** | Shared Workspace | 共享規格、任務、版本、證據 |

模型名稱只是預設範例，可換成任何具備相應能力的代理。實作者不能核准自己的成果。

## 🧩 小隊如何一起工作？

```mermaid
flowchart TD
 A["🧑‍🚀 人類：提出想法"] --> B["🦉 規格與計畫"]
 B --> C{"人類核准？"}
 C -->|否| B
 C -->|是| D["🐱 實作與提交"]
 D --> E["🦉 獨立審核"]
 E -->|需修正| D
 E -->|技術瓶頸：重新授權| F["🦊 專業修復"]
 F --> E
 E -->|通過| G["🧑‍🚀 最終驗收與發布"]
 G -. 選用：另行核准 .-> H["🐝 限期自主研究"]
```

GitHub 是大家的共同筆記本，不是自動喚醒 AI 的魔法按鈕。V1.0 預設由人類觸發各角色。

## 🚀 五分鐘上手

1. 建立自己的專案（可以是私人 repository）。
2. 固定 ACF commit，複製 [專案範本](templates/project/) 到專案根目錄。
3. 填寫 SPEC、角色、授權及核准任務。
4. 使用 [指令小抄](docs/PROMPTS.md) 讓代理直接讀取 GitHub。
5. 提交成果、獨立審核、人類核准發布。

## 💬 不再當 AI 之間的傳話筒

> 🧑‍🚀「請依 ACF 建立正式規格。」
>
> 🐱「請讀取 GitHub 已核准的任務並實作。」
>
> 🦉「Muse 完成了，請直接審核指定成果。」

## 📚 小隊工具箱

| 文件 | 用途 |
|---|---|
| [📜 AGENTS.md](AGENTS.md) | 所有角色的共同契約 |
| [🧭 Workflow](docs/WORKFLOW.md) | 任務、交接與狀態 |
| [🔍 Review](docs/REVIEW.md) | 驗收及 Codex 分流 |
| [🔐 Security](docs/SECURITY.md) | 權限、公開與私人界線 |
| [🐝 Autonomy](docs/AUTONOMY.md) | 受限自主研究 |
| [💬 Prompts](docs/PROMPTS.md) | 可複製指令 |
| [🧱 Schemas](schemas/) | 機器可讀 JSON Schema |
| [🎒 Templates](templates/project/) | 新專案起點 |
| [🧪 Examples](examples/) | 虛構案例 |
| [✅ Validation](docs/VALIDATION.md) | 驗證方式與限制 |

## 🔒 小隊約定

公開的是框架，不是私人專案資料。權限最小化、證據可追溯、人類掌握發布，自主排程預設關閉。

## 🌍 English

ACF is a model-neutral, human-governed collaboration protocol for planning, implementation, independent review and bounded research. Use a pinned framework revision, scoped tasks and GitHub handoffs. Automation and access must be separately verified; this framework does not automatically orchestrate external agents.

<div align="center">

**Made for curious humans and their AI teammates. 🐾**

[MIT License](LICENSE)

</div>
