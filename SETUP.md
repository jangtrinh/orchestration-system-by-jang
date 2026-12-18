# SETUP — instructions for the AI agent installing this system

You are installing **Orchestration System by Jang** for your human. Follow the
steps in order. Detect before you ask; ask at most 5 questions, all in one message.
Do not modify `SKILL.md` or `references/` — local choices go only in
`orchestration-config.md`.

Success test for this setup:
- S1 `orchestration-config.md` exists, every field filled or `n/a`, no `<...>` left.
- S2 The system folder sits where your runtime loads it (§2), or a pointer line
  exists in an always-loaded instruction file.
- S3 A fresh session (or re-read of the instruction file) can find `SKILL.md`.
- S4 The dry-run task spec in §6 is complete and cites acceptance IDs.
- S5 You reported S1–S4 to your human with evidence, including anything NOT verified.

## 1. Detect (read-only; no questions yet)

Record each finding as FACT (observed) or ASSUMPTION.

| Detect | How |
|---|---|
| Runtime | Which one you are running in; also look for `~/.claude/`, `.claude/`, `~/.codex/`, `AGENTS.md`, `.cursor/rules/`, `GEMINI.md`, `~/.gemini/`, `~/.grok/`, and `agy`, `grok`, or `orca` binaries |
| Can spawn sub-agents? | Do you have a tool/command that launches another agent with its own context? |
| Worker models | Live models you can choose at spawn time (`agy models`, `grok models`, tool schema, CLI `--help`, config files) |
| Effort control | Does the spawn tool/CLI itself accept a reasoning-effort/thinking-budget parameter? A prompt-only convention does not count — note it under human-specific notes |
| Work domain | Git repo present? Code files? Or documents/data/design assets? |
| State-change evidence | git (diff) · files (mtime/snapshot) · external system (API/DB/doc versions) |
| OS shell | POSIX (macOS/Linux) or Windows (PowerShell) |
| Project root & control plane | Folder your human named (else current working directory); also check for an existing central skills/config control-plane repo in monorepo or multi-repo setups |
| Existing rules | Orchestration/delegation rules already active — check BOTH project files (`CLAUDE.md`, `AGENTS.md`, `GEMINI.md`, `.cursor/rules/`, `.claude/`) AND global ones (`~/.claude/CLAUDE.md`, `~/.claude/rules/`, `~/.codex/AGENTS.md`, `~/.gemini/GEMINI.md`) plus anything already in your own context. Never overwrite them |
| Can you ask your human? | Interactive chat available, or headless/unattended run |

## 2. Choose install location

| Runtime | Put the folder at | Pointer line goes in |
|---|---|---|
| Claude Code | `~/.claude/skills/orchestration-system-by-jang/` (global) or `.claude/skills/…` (project) | `CLAUDE.md` — required for project scope; optional for global (skills auto-load by description) |
| Antigravity (`agy`) / Gemini CLI | `~/.gemini/orchestration-system-by-jang/` or project | `GEMINI.md` |
| Grok CLI (`grok`) | `~/.grok/skills/orchestration-system-by-jang/` or central skills store | runtime rules / adapter file |
| Codex CLI | `~/.codex/skills/orchestration-system-by-jang/` if skills are supported, else any path | `AGENTS.md` |
| Cursor | `.cursor/orchestration-system-by-jang/` | a rule in `.cursor/rules/` (always apply) |
| Orca | same as the agent runtime Orca launches | that runtime's file |
| Other / chat-only | any stable path, or paste `SKILL.md` into the system prompt | system prompt / custom instructions |

### Scaling across workspaces

| Layout | Where to install | How to keep boundaries clean |
|---|---|---|
| **Single repo** | Runtime's project or global folder | One `orchestration-config.md` next to `SKILL.md` |
| **Monorepo** | Once at monorepo root (or user global dir) | Declare exact package/dir paths in `Allowed to change` per task; isolate parallel writers with git worktrees |
| **Multi-repo / portfolio** | Once in a central skills/config repo, linked/symlinked into each runtime home | Keep public vs private repos partitioned (separate licenses, separate external evidence dirs outside Git, zero private paths in public repos) |

Pointer line (adapt path):
`Before delegating to, spawning, or supervising any agent, read <path>/SKILL.md and <path>/orchestration-config.md and follow them.`

## 3. Ask your human (one message, ≤5 questions, skip any you detected)

1. Global (all projects) or this project only?
2. Which models may workers use, cheapest to strongest? (Offer what you detected.)
3. Where should plans and reports live? (Default: `plans/` and `plans/reports/`.)
4. Which actions always need their approval? (Default: delete, publish, deploy,
   merge, migrate, spend money, send messages to people.)
5. Only if §1 found existing orchestration rules: which wins on conflict?
   (Default: **existing rules win**; this system fills gaps they don't cover.)

If they don't answer, or you run headless and cannot ask, use the defaults, mark
them ASSUMPTION in the config, and list the unasked questions in your §7 report.

## 4. Write `orchestration-config.md`

Copy `orchestration-config.template.md` to `orchestration-config.md` in the same
folder and fill every field from §1 and §3. Pick:

- **Routing mode:** `multi-tier` (≥2 models) or `single-model` (1 model; see
  `references/provider-notes.md`).
- **Pin method:** `git` · `file-snapshot` · `external-state` (can list several).
- **Adapter:** the matching section name from `references/runtime-adapters.md`.
- **Mode for "no sub-agents":** if you cannot spawn agents, set adapter to
  `single-session` and read its limits.
- **Precedence:** from §3 question 5. If existing rules name a specific spawn
  mechanism (e.g. a mandated orchestrator), set the adapter to that runtime's
  section, not the generic one.

## 5. Install

1. Put the whole folder at the §2 location (create parent dirs as needed). With
   git, prefer cloning straight there so `git pull` updates it later:
   `git clone https://github.com/jangtrinh/orchestration-system-by-jang.git <location>`.
   Otherwise copy the downloaded folder (copy, never move or delete the source). If a folder with that name exists,
   compare first; never overwrite silently — ask your human.
2. Add the pointer line to the instruction file, appended, not replacing anything.
   Skip if the runtime auto-loads skills by description and the human chose global.

## 6. Verify (dry run — no workers launched)

1. Re-open the installed `SKILL.md` and `orchestration-config.md` from their final
   paths (proves S2/S3).
2. Search the config for unfilled `<` placeholders; there must be none (S1).
   - *Optional (`2b`):* Run the zero-dependency checker:
     `python3 <path>/scripts/verify-setup.py --config <path>/orchestration-config.md [--pointer <instruction-file>]`.
3. Draft, but do not dispatch, one task spec for a harmless sample task
   ("summarize the README of this project") using `references/dispatch-contract.md`
   §1, with acceptance IDs A1/C1/V1 and a routing line from the config (S4).
4. If your runtime can spawn agents and the human agrees, optionally dispatch that
   sample to the cheapest tier and run the §3 post-checks on the result.

## 7. Report to your human

Reply in chat. If you ran headless, also write the same report to
`orchestration-setup-report.md` next to the config. Lead with what was NOT verified. Then: install path, pointer file changed (with the
exact line added), config summary (runtime, routing mode, pin method, approval
gates), the dry-run spec, and open questions. Keep the report short.
