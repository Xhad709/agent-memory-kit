# Agent-Memory Index

Read `about-me.md` and this file at task start. Load other files on demand only when a branch matches:

- Code implementation, testing, CLI tooling, infrastructure -> read `playbooks/coding-and-ops.md`
- Technical docs, READMEs, RFCs, prose editing -> read `playbooks/writing-and-docs.md`
- User says `handoff` / `pickup` (or 交接 / 接手) or asks about active project status -> read `projects.md` and invoke `agent-memory` skill
- User says `wrap-up` (or 收工) or resolves conflicting preferences -> read target playbook + `pending.md` and invoke `agent-memory` skill
