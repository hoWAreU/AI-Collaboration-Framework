# Upstream study → minimal implementation

Read the public documentation and targeted implementation source at these exact upstream commits on 2026-12-16 (UTC+8). No upstream code copied; implementation is original, narrow and opt-in. Upstream project capability claims were read, not independently installed or benchmarked.

| Upstream / pinned source | Observed mechanism | Our decision |
|---|---|---|
| [A2A protobuf model](https://github.com/a2aproject/A2A/blob/bdd9c9edfaeb11c33714fee059bd73c65ddda4d9/specification/a2a.proto), Task / TaskState / TaskStatus / Artifact | Separate stable tasks, lifecycle, messages and artifacts. | Distinct request, claim, result, review files on shared Git; versioned profile and result binding. No server, streaming, agent discovery or wire compatibility claim. |
| [Agent Nexus server.py](https://github.com/Zamesback/agent-nexus/blob/0f83712fc47b5f726e2f4abff5dfb0502019ec4c/server.py#L639) | Shared JSON board; filesystem advisory lock, separate agent roles, Git snapshots. Local locking does not protect independent cloud environments. | No mutable monolithic board. Derive status from immutable stage records; use remote non-force fast-forward and exact prior HEAD on one dedicated branch. No local daemon/API. |
| [MCP Agent Mail models](https://github.com/Dicklesworthstone/mcp_agent_mail_rust/blob/3945bf1c134544f575f295750c08f92c7310e492/crates/mcp-agent-mail-core/src/models.rs#L119), [sync consistency](https://github.com/Dicklesworthstone/mcp_agent_mail_rust/blob/3945bf1c134544f575f295750c08f92c7310e492/docs/planning/SYNC_STRATEGY.md) | Addressable agents, messages, acknowledgements, advisory reservations. Transactional DB authoritative, Git archive secondary. | Address requests to named researchers; Git only holds exchange records, original application owns its data. No new SQLite service. Durable result digest and human review, no silent acknowledgement. |
| [GitHub Agentic Workflows safe-output job compiler](https://github.com/github/gh-aw/blob/93bc0e3c32beab55bb38940b8196e6f6c088dd5f/pkg/workflow/compiler_safe_outputs_job.go) and [safe-output docs](https://github.com/github/gh-aw/blob/93bc0e3c32beab55bb38940b8196e6f6c088dd5f/.github/aw/safe-outputs.md) | Separates read-only agent reasoning from explicitly scoped mutations and named validation steps. | Read-only check/status/CI; explicit single-record append. No AI engine, workflow compiler, secret, paid model request or new schedule. Human review remains distinct from writing. |
| [Beads atomic claim interface](https://github.com/gastownhall/beads/blob/4c21ddec803fe9c9c36e23d4605b0eade98af753/internal/storage/dolt/issue_claimer.go) | Compare-and-set claim plus verification of winning ownership; current task store uses Dolt. | Git non-force CAS-style claim path and readback, no global store, task graph or automatic retries. Real local Git contention test. |

## Relationship to ACF

This additive experimental profile is based on the currently published main at the time of work and does not alter the existing schema/workflow files, VERSION, or the separately reviewed draft V1.1. It is specifically for bounded information research, not coding release or general-purpose project scheduling.

| Mailbox | Existing ACF concepts |
|---|---|
| request (explicit human approval) | approved task/scope and approval_ref |
| immutable claim | start work / in_progress |
| result with sources | research handoff, submitted or blocked |
| result digest and human review | exact reviewed result; accepted or changes_requested |
| derived read-only status | STATUS index / next_actor |
| STOP, deadline & no retry | bounded autonomy safety; existing project-specific guards still apply |

There is deliberately **no migration** and no conversion of historic task records. A project may adopt it separately only after relevant agents' actual read/write/commit/CAS capabilities, the authority model, and any native scheduled execution have been independently tested. The standard library client and regression tests are a reference implementation, not evidence that all hosted AI products can execute the client.

What was omitted: central server, autonomous agent wake-up, remote model inference, automatic reclaims, graph scheduling, multi-vendor A2A networking, review-as-release, automatic permission changes. These are unnecessary for a small, human-governed research mailbox.
