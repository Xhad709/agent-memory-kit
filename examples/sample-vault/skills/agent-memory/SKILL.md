---
name: agent-memory
description: >-
  Maintain shared cross-agent memory, task playbooks, and dual-layer session handoffs across Grok Build,
  OpenAI Codex, Claude Code, and Antigravity. Use when the user says "wrap-up" / "收工" to distill new rules,
  "handoff" / "交接" to snapshot progress, "pickup" / "接手" to resume work, or resolves pending rule conflicts.
user-invocable: true
when-to-use: "User triggers wrap-up / 收工, handoff / 交接, pickup / 接手, or asks to sync cross-agent memory."
---

# Shared Cross-Agent Memory (`agent-memory`)

Shared memory root: `~/Agent-Memory`

## 1. `wrap-up` / `收工`: Distill Rules into Playbooks

1. **Extract durable user rules only**: review the current conversation for explicit corrections, confirmed preferences, and repeatable workflow decisions stated by the user. Ignore one-off task parameters.
2. **Route by task domain (never by AI vendor)**: inspect `~/Agent-Memory/INDEX.md` and the matching file under `playbooks/`. If a genuinely new recurring task domain emerges, create `playbooks/<domain>.md` and add a pointer line to `INDEX.md`.
3. **One-line format**:
   - Write one concise sentence per rule stating what to do or avoid, ending with `(YYYY-MM-DD)`.
   - Replace superseded rules in place when the user explicitly updates an earlier rule.
4. **Conflict queue (`pending.md`)**: when a rule contradicts an existing playbook entry and intent is ambiguous, record it in `~/Agent-Memory/pending.md` instead of guessing. Ask at most **3** clarifying questions at once; move approved items to `playbooks/` after confirmation.
5. **Completion report**: state how many rules were added or updated, which playbooks changed, and whether any items entered `pending.md`.

## 2. `handoff` / `交接`: Dual-Layer Session Snapshot

1. **Layer 1 — Project `HANDOFF.md` (when working inside a project directory with non-trivial state)**:
   - Write or overwrite `HANDOFF.md` at the project root as a clean state snapshot (not an append-only log). Increment `Revision: <n>` on updates. Reference code and docs by file path rather than copying blocks:
     ```markdown
     # Handoff: <one-line task title>
     Revision: <int> | Path: <absolute project path>

     ## Goal
     <target outcome and completion bar>

     ## Decisions
     - <decision>: <brief rationale> (User confirmed)
     - <decision>: <brief rationale> (Agent assumed, unconfirmed)

     ## Dead Ends to Avoid
     - <approach tried>: <why it failed>

     ## Progress
     - Done: <completed items> (verified / unverified)
     - In progress: <exact stopping point and uncommitted state>

     ## Key Files
     - <path>: <why it matters>

     ## Next Step
     <prioritize the user's latest instruction; otherwise carry forward the clear next action>

     ## Notes
     - <constraints, gotchas, or open questions>
     ```
2. **Layer 2 — Global Index (`~/Agent-Memory/projects.md`)**:
   - Update or add the project's entry in `projects.md` (`Where`, optional `Handoff` file path, `Progress`, `Next Step`, `Notes`). Remove projects the user marks as permanently finished.
3. **Verify & provide a resume prompt**:
   - Read back modified files to confirm clean writes. Do not run `git commit` or `git push` unless asked.
   - Output a one-line opener the user can paste into Grok Build, Codex, Claude Code, or Antigravity (e.g., `pickup <project>, <specific next task>`).

## 3. `pickup` / `接手`: Fast Cross-Agent Resume

1. **Locate the workstream**: read `~/Agent-Memory/projects.md` to locate the named project (or match by current working directory / most recent active entry).
2. **Load context**: read the linked project `HANDOFF.md` (if present) and any matching `playbooks/*.md` from `INDEX.md`.
3. **Execute directly**:
   - Act on the user's new instruction immediately, or continue from `Next Step` if none was added.
   - Skip ceremonial recaps of goals and history. Verify local state (such as `git status`) only when the next action depends on mutable files, and surface discrepancies only if they affect execution.
   - Prior handoff notes do not grant fresh permission for destructive or external actions (pushing, deleting user files, publishing).

## 4. Security Guardrail

Never write passwords, API keys (`xai-...`, `sk-...`, `ghp_...`), SSH private keys, tokens, financial account numbers, or government IDs into `~/Agent-Memory` or any `HANDOFF.md`.
