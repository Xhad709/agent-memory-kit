"""Bilingual Markdown and Agent Skill templates for cross-agent memory vaults."""

from __future__ import annotations

from datetime import date
from pathlib import Path
from typing import Dict


def render_vault_templates(vault_root: Path, lang: str = "en", stamp: str | None = None) -> Dict[str, str]:
    """Return relative file paths mapped to rendered Markdown contents."""
    today = stamp or date.today().isoformat()
    vault_str = str(vault_root)
    if lang == "zh":
        return _zh_templates(vault_str, today)
    return _en_templates(vault_str, today)


def render_global_rules_block(vault_root: Path, lang: str = "en") -> str:
    """Return the thin context-pointer block to append to global AGENTS.md or CLAUDE.md."""
    vault_str = str(vault_root)
    if lang == "zh":
        return (
            "## 共享记忆 (Agent-Memory)\n\n"
            f"- 跨 AI（Grok Build、Codex、Claude Code、Antigravity）共享记忆位于 `{vault_str}`。"
            "新任务开始时按需读取其中的 `about-me.md` 与 `INDEX.md`，命中具体任务分支时再读取 `playbooks/` 下对应手册，不一次性全量加载。\n"
            "- 口令触发：用户说「收工」(wrap-up)、「交接」(handoff)、「接手」(pickup) 时，调用 `agent-memory` 技能更新或读取 `playbooks/`、`projects.md` 与 `pending.md`。"
            "密码、API Key、私钥、银行卡、身份证号等敏感信息绝不写入记忆库。\n"
            "- 主动轻提醒（纯问答、小修改或排错中途不提；同一时机只提一次，等用户确认才写盘）：\n"
            "  - 若本轮对话中用户纠正过 Agent 做法或提出了可跨会话复用的新偏好，在交付末尾单独附一行：`💡 记忆提醒：本轮有新偏好（<一句话概括>），回复「收工」即可归档进共享手册。`\n"
            "  - 若多步任务刚完成一个明确阶段或上下文变长且无改到一半的文件，在交付末尾单独附一行：`🔄 交接提醒：<一句话原因>，若要换窗口或换 AI 继续，回复「交接」即可保存进度。`\n"
        )
    return (
        "## Shared Memory (Agent-Memory)\n\n"
        f"- Cross-agent shared memory (Grok Build, Codex, Claude Code, Antigravity) lives at `{vault_str}`. "
        "At task start, read `about-me.md` and `INDEX.md`; load specific `playbooks/*.md` files only when the task matches their trigger branch.\n"
        "- Trigger commands: when the user says `wrap-up` (收工), `handoff` (交接), or `pickup` (接手), invoke the `agent-memory` skill to update or read `playbooks/`, `projects.md`, and `pending.md`. "
        "Never write API keys, tokens, passwords, private keys, or personal IDs into memory files.\n"
        "- Lightweight nudges (skip on quick Q&A or mid-debugging; mention at most once per milestone and wait for confirmation before writing):\n"
        "  - When the user corrects agent behavior or states a reusable preference, append one line at delivery end: `Tip: New reusable preference noted (<summary>). Reply \"wrap-up\" to save it to playbooks.`\n"
        "  - When a multi-step milestone finishes cleanly or context grows long, append one line: `Handoff: <reason>. Reply \"handoff\" to snapshot progress before switching sessions or agents.`\n"
    )


def _en_templates(vault_str: str, today: str) -> Dict[str, str]:
    return {
        "INDEX.md": (
            "# Agent-Memory Index\n\n"
            "Read `about-me.md` and this file at task start. Load other files on demand only when a branch matches:\n\n"
            "- Code implementation, testing, CLI tooling, infrastructure -> read `playbooks/coding-and-ops.md`\n"
            "- Technical docs, READMEs, RFCs, prose editing -> read `playbooks/writing-and-docs.md`\n"
            "- User says `handoff` / `pickup` (or 交接 / 接手) or asks about active project status -> read `projects.md` and invoke `agent-memory` skill\n"
            "- User says `wrap-up` (or 收工) or resolves conflicting preferences -> read target playbook + `pending.md` and invoke `agent-memory` skill\n"
        ),
        "about-me.md": (
            "# About Me\n\n"
            "## Focus & Stack\n"
            "- Role: Software engineer building developer tools, backend services, and multi-agent workflows.\n"
            "- Primary stack: Python, TypeScript, Linux/macOS CLI tooling, GitHub Actions.\n"
            "- Active coding agents: Grok Build, OpenAI Codex, Claude Code, Google Antigravity.\n\n"
            "## Communication Style\n"
            "- Lead with the conclusion and impact, followed by concrete actions and necessary evidence.\n"
            "- Write direct, concise prose; avoid defensive disclaimers, filler transitions, and formulaic contrasts.\n"
            "- Keep genuine constraints, edge cases, and unverified assumptions explicit.\n\n"
            "## Ask Before Acting\n"
            "- Installing new system-wide dependencies, external plugins, or modifying global shell profiles.\n"
            "- Pushing to remote branches, deleting existing user files, or mutating production resources.\n"
            "- Resolving contradictory preferences across sessions (log them in `pending.md` instead of guessing).\n"
        ),
        "playbooks/coding-and-ops.md": (
            "# Playbook: Coding & Operations\n\n"
            "One sentence per rule: state what to do or avoid, stamped with `(YYYY-MM-DD)`.\n\n"
            f"- Modify existing files in place unless explicitly asked to create a new version or separate copy. ({today})\n"
            f"- Place newly created helper files alongside related files rather than spawning deep nested subdirectories. ({today})\n"
            f"- Back up global agent configuration files before editing and keep skills compatible across Grok Build, Codex, Claude Code, and Antigravity. ({today})\n"
        ),
        "playbooks/writing-and-docs.md": (
            "# Playbook: Writing & Documentation\n\n"
            "One sentence per rule: state what to do or avoid, stamped with `(YYYY-MM-DD)`.\n\n"
            f"- State claims, scope, and limitations directly without defensive throat-clearing or empty \"not X, but Y\" framing. ({today})\n"
            f"- Keep technical documentation aligned with actual CLI flags and verified behavior whenever interfaces change. ({today})\n"
        ),
        "projects.md": (
            "# Active Projects\n\n"
            "One entry per active workstream: Where, Progress, Next Step, Notes (plus optional project `HANDOFF.md` path).\n\n"
            "## Example Service Refactor\n"
            "- **Where**: `~/workspace/example-service`\n"
            "- **Progress**: Extracted storage interface and passing local unit tests.\n"
            "- **Next Step**: Wire retry middleware and run integration suite.\n"
            "- **Notes**: Replace or delete this sample entry once you record your first real handoff.\n"
        ),
        "pending.md": (
            "# Pending Decisions\n\n"
            "Log conflicting or ambiguous cross-session rules here instead of guessing. Ask the user at most 3 items at a time, then move confirmed rules into `playbooks/`.\n\n"
            "(No pending items)\n"
        ),
        "skills/agent-memory/SKILL.md": _skill_markdown(vault_str),
    }


def _zh_templates(vault_str: str, today: str) -> Dict[str, str]:
    return {
        "INDEX.md": (
            "# Agent-Memory 索引\n\n"
            "开工先读 `about-me.md` 与本文件；其余文件按当前任务命中分支按需读取，不一次性全量加载：\n\n"
            "- 代码开发、测试、服务器运维、多端配置维护 -> 读 `playbooks/coding-and-ops.md`\n"
            "- 技术文档、方案撰写、文稿修改与润色 -> 读 `playbooks/writing-and-docs.md`\n"
            "- 用户说「交接」「接手」(handoff / pickup) 或询问在办项目进展 -> 读 `projects.md` 并调用 `agent-memory` 技能\n"
            "- 用户说「收工」(wrap-up) 或处理前后冲突规矩 -> 读对应手册与 `pending.md` 并调用 `agent-memory` 技能\n"
        ),
        "about-me.md": (
            "# 关于我\n\n"
            "## 背景与主线\n"
            "- 角色与方向：关注工程工具、自动化脚本与多 Agent 协作工作流开发。\n"
            "- 常用工具链：Grok Build、OpenAI Codex、Claude Code、Google Antigravity。\n\n"
            "## 沟通偏好\n"
            "- 先给结论与关键影响，再给行动与必要证据；代码、命令和技术标识保留英文。\n"
            "- 表达直接、具体：删去预设辩解、免责铺垫和空洞套话，保留真正影响判断的前提与边界。\n\n"
            "## 必须先问我的事\n"
            "- 安装新的外部技能、全局大型依赖或改动系统环境前先问。\n"
            "- 涉及推送远端仓库、删除已有文件、线上发布等不可逆操作先问。\n"
            "- 前后说法不一致或拿不准的规矩，写入 `pending.md` 等我拍板，不替我做主。\n"
        ),
        "playbooks/coding-and-ops.md": (
            "# 操作手册：代码、运维与多端配置\n\n"
            "每条规矩一句话，只写做什么、不做什么，末尾标更新日期。\n\n"
            f"- 修改已有文件时默认直接改原件，仅在明确要求另存或指定新版本时才新建文件。（{today}）\n"
            f"- 确需新建文件时默认与原文件放在同一目录，不随意拆分多层子文件夹。（{today}）\n"
            f"- 调整全局规则或安装通用 Skill 时兼顾 Grok Build、Codex、Claude Code 与 Antigravity 多端兼容，改配置前先备份。（{today}）\n"
        ),
        "playbooks/writing-and-docs.md": (
            "# 操作手册：写作与文档修改\n\n"
            "每条规矩一句话，只写做什么、不做什么，末尾标更新日期。\n\n"
            f"- 正文与说明直接陈述判断、结论和适用范围，删去预设辩解、套话过渡与“不是 X 而是 Y”式空洞对比。（{today}）\n"
            f"- 命令行参数或对外接口行为变更时，同步更新关联文档与示例。（{today}）\n"
        ),
        "projects.md": (
            "# 项目进度表\n\n"
            "一件事一条：在哪、做到哪、下一步、注意什么（如有项目内深度交接快照，附上 `HANDOFF.md` 路径）。\n\n"
            "## 示例项目（首次交接时可直接替换）\n"
            "- **在哪**：`~/workspace/example-project`\n"
            "- **做到哪**：已完成核心模块拆分并通过本地单元测试。\n"
            "- **下一步**：补充集成验证与命令行说明。\n"
            "- **注意什么**：不要将任何 API Key 或凭据写入记忆库。\n"
        ),
        "pending.md": (
            "# 待我拍板\n\n"
            "同一件事前后说法不一样、或 Agent 拿不准的规矩先记在这里，一次最多问三条，用户点头后再移入 `playbooks/`。\n\n"
            "（当前无待拍板事项）\n"
        ),
        "skills/agent-memory/SKILL.md": _skill_markdown(vault_str),
    }


def _skill_markdown(vault_str: str) -> str:
    return f"""---
name: agent-memory
description: >-
  Maintain shared cross-agent memory, task playbooks, and dual-layer session handoffs across Grok Build,
  OpenAI Codex, Claude Code, and Antigravity. Use when the user says "wrap-up" / "收工" to distill new rules,
  "handoff" / "交接" to snapshot progress, "pickup" / "接手" to resume work, or resolves pending rule conflicts.
user-invocable: true
when-to-use: "User triggers wrap-up / 收工, handoff / 交接, pickup / 接手, or asks to sync cross-agent memory."
---

# Shared Cross-Agent Memory (`agent-memory`)

Shared memory root: `{vault_str}`

## 1. `wrap-up` / `收工`: Distill Rules into Playbooks

1. **Extract durable user rules only**: review the current conversation for explicit corrections, confirmed preferences, and repeatable workflow decisions stated by the user. Ignore one-off task parameters.
2. **Route by task domain (never by AI vendor)**: inspect `{vault_str}/INDEX.md` and the matching file under `playbooks/`. If a genuinely new recurring task domain emerges, create `playbooks/<domain>.md` and add a pointer line to `INDEX.md`.
3. **One-line format**:
   - Write one concise sentence per rule stating what to do or avoid, ending with `(YYYY-MM-DD)`.
   - Replace superseded rules in place when the user explicitly updates an earlier rule.
4. **Conflict queue (`pending.md`)**: when a rule contradicts an existing playbook entry and intent is ambiguous, record it in `{vault_str}/pending.md` instead of guessing. Ask at most **3** clarifying questions at once; move approved items to `playbooks/` after confirmation.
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
2. **Layer 2 — Global Index (`{vault_str}/projects.md`)**:
   - Update or add the project's entry in `projects.md` (`Where`, optional `Handoff` file path, `Progress`, `Next Step`, `Notes`). Remove projects the user marks as permanently finished.
3. **Verify & provide a resume prompt**:
   - Read back modified files to confirm clean writes. Do not run `git commit` or `git push` unless asked.
   - Output a one-line opener the user can paste into Grok Build, Codex, Claude Code, or Antigravity (e.g., `pickup <project>, <specific next task>`).

## 3. `pickup` / `接手`: Fast Cross-Agent Resume

1. **Locate the workstream**: read `{vault_str}/projects.md` to locate the named project (or match by current working directory / most recent active entry).
2. **Load context**: read the linked project `HANDOFF.md` (if present) and any matching `playbooks/*.md` from `INDEX.md`.
3. **Execute directly**:
   - Act on the user's new instruction immediately, or continue from `Next Step` if none was added.
   - Skip ceremonial recaps of goals and history. Verify local state (such as `git status`) only when the next action depends on mutable files, and surface discrepancies only if they affect execution.
   - Prior handoff notes do not grant fresh permission for destructive or external actions (pushing, deleting user files, publishing).

## 4. Security Guardrail

Never write passwords, API keys (`xai-...`, `sk-...`, `ghp_...`), SSH private keys, tokens, financial account numbers, or government IDs into `{vault_str}` or any `HANDOFF.md`.
"""
