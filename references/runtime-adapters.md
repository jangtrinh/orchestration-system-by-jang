# Runtime adapters — map abstract operations to your runtime

`SKILL.md` speaks in abstract operations. Use the section named in
`orchestration-config.md`. Commands are examples: confirm against your installed
version's `--help`/docs before relying on them.

## Abstract operations

| Operation | Meaning |
|---|---|
| `run` | Namespace for one objective; groups tasks and messages |
| `task` | Durable work item with a spec and dependencies |
| `attempt` | One launch of a task; retries get a new attempt ID |
| `launch` | Start a worker on a task with a chosen model (+ effort, placement) |
| `wait` | Block on completion / question / escalation |
| `ask/reply` | Worker question → controller answer |
| `complete` | Worker's single completion message (contract §4) |
| `release` | Free the worker after accepted completion |
| `isolate` | Separate copy/branch/workspace for parallel writers |

## Claude Code

| Operation | Mapping |
|---|---|
| run / task | Plan folder + acceptance.md (task-list tools if available) |
| attempt | Each sub-agent launch; record the returned agent ID |
| launch | Agent/Task tool with an agent type and optional model. Keep same-runtime workers **in-session**; use an external orchestrator (e.g. Orca) only when cross-runtime isolation or visible workspaces are needed. Omit named-teammate flags (such as `name`) for ordinary subagents when no multiplexer pane supports them |
| isolate | Use `isolation: "worktree"` (or a copied folder without git) for parallel writers |
| wait | Background completion notification; idle ≠ done |
| ask/reply | Message tool to the agent ID, only if that agent type has one |
| complete | Final report text, or a file at the declared report path |
| release | Automatic when the sub-agent ends; remove finished worktrees after verification |

Check each agent type's tool list before dispatch: types without a messaging tool
must write their report to an exact file path you then read.

## Antigravity (`agy`)

Query live callable slugs with `agy models` before every wave — model IDs change
frequently, so never hardcode stale slugs.

| Operation | Mapping |
|---|---|
| launch (headless) | `agy -p "$(cat brief.md)" --model <id> --add-dir <abs-path> --print-timeout <dur> --log-file <log>` |
| isolate | `--add-dir` scopes the workspace (CWD alone does not); use one git worktree per parallel writer |
| complete | Single final text blob plus `.log` trace and declared report file (confirm model in log) |
| release | Process exit; remove finished worktrees after independent verification |

When driving an interactive session on a flagship orchestrator tier, keep the
flagship on architecture, spec authoring, coordination, and final verification,
and delegate bounded, machine-checkable tasks to cheaper worker tiers; always
re-verify ground truth independently.

## Grok CLI (`grok`)

Query live callable models with `grok models`.

| Operation | Mapping |
|---|---|
| launch | Run via sandboxed/allow-listed prompt or worker wrapper with explicit `--model <id>` |
| isolate | Run write tasks in an isolated git worktree (prefer one substantial scoped task over many tiny calls) |
| complete | Exit status plus declared report file and independent diff check |
| release | Process exit; verify changes with a **different** runtime before removing the worktree |

## Codex CLI (optional, externally orchestrated)

Re-check current flags and callable models with `codex --help` after upgrades.

| Operation | Mapping |
|---|---|
| launch | `codex exec -m <model> -c model_reasoning_effort=<level> -s <sandbox> -C <dir> "<spec>"` |
| isolate | One `git worktree add` (or copied folder) per writer; point `-C` at it |
| complete | Exit code **plus** report file at the declared path (exit 0 ≠ done) |
| release | Process exit; remove the worktree/copy after verification |

Sandbox: reviews `read-only`; building `workspace-write`; full access only inside a
disposable, isolated environment.

## Orca (visible terminals, worktrees, Run/Task/Dispatch lifecycle)

Load current syntax first: `orca status --json`, `orca skills get orca-cli`,
`orca skills get orchestration`. Installed guides own current CLI syntax.
Write multiline briefs to a file and pass `--spec-file` / `--body-file` (avoid shell heredocs).

| Operation | Mapping |
|---|---|
| quick launch (implicit Run) | `orca orchestration worker-start --environment local --spec-file <brief> --worktree current\|new-child\|new-top-level --agent <id> [--model <id> --effort <lvl>] --json` |
| explicit DAG (optional) | `orca orchestration run-create --objective "<product · outcome>" --json`, then `orca orchestration task-create --task-title … --display-name … --spec-file … [--deps '["task_x"]'] --json`, then `worker-start --task <id>` |
| custom agent profile | `orca terminal create --command "claude --agent <profile>" --json` → `orca terminal wait --for tui-idle` → `worker-start --task <id> --terminal <handle>` |
| wait | **End your turn and let Orca wake you** (never poll or run watch scripts). Run `orca orchestration check --wait --types worker_done,escalation,question --timeout-ms 900000 --json` only when running as a terminal coordinator or when a wake message instructs it |
| read / steer | `orca orchestration worker-read --dispatch <id>` and `orca orchestration send --to dispatch:<id> --subject … --body-file …` (Chat-mode workers have no terminal) |
| ask/reply | `orca orchestration reply --id <msg-id> --body-file … --json` |
| complete | `orca orchestration send --type worker_done --task-id … --dispatch-id … --outcome succeeded\|failed --report-path … --json` |
| release / keep | Finished workers **auto-release** unless started with `--keep-open` or retained via `orca orchestration worker-keep-open --dispatch <id>`; explicit cleanup uses `orca orchestration worker-release --dispatch <id>` |

A valid `worker_done` settles task + dispatch; don't also mark the task completed.
If launched from a non-Orca session where supervised Run fails (`no_active_sender_terminal`),
use a **Full handoff** (`orca worktree create --name <slug> --no-parent --agent <id> --prompt "<brief>" --json`)
and verify the result directly in the controller session.

## Cursor / Gemini CLI / other IDE agents

If the tool can launch background or parallel agents, map `launch` to that feature
and require every worker to write its report to the declared path. If it cannot,
use `single-session` below.

## Generic runtime

Minimum: launch with a chosen model, a unique attempt ID, a completion signal
you can wait on, and a report file path. Without a question channel, workers
must assume-and-state instead of asking (see the preamble).

## single-session (no sub-agents)

You play every role in sequence. What still applies: acceptance IDs, the spec
template (as your own brief), state pin, post-checks, approval gates, the report
format. What breaks: builder ≠ verifier. Mitigate: ask the human to open a
**fresh session** with only the verifier brief (§5) and the result; if that is
impossible, state plainly in the report that verification was not independent.
