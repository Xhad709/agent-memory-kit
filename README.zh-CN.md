# agent-memory-kit (`amem`)

面向 **Grok Build**、**OpenAI Codex**、**Claude Code** 与 **Google Antigravity** 的本地跨 Agent 共享记忆、按活分类操作手册与双层任务交接工具。

[English README](./README.md)

## 解决什么问题

在同一台电脑上混用多款终端或 IDE 编程 Agent 时，通常会遇到两件事：

1. **偏好割裂**：在 Codex 里纠正过的代码习惯或文风要求，换到 Grok Build、Claude Code 或 Antigravity 又得重说一遍。
2. **上下文膨胀**：把所有规则全塞进全局 `AGENTS.md` 或 `CLAUDE.md`，每次对话无论干什么活都要重复消耗常驻 Token。

`agent-memory-kit` 在本地维护一个纯 Markdown 目录（默认 `~/Agent-Memory`），用薄路由表做**按需读取**，并通过标准 `SKILL.md` 软链接同时挂载到四端：

- **薄入口按需加载（`INDEX.md` + `about-me.md`）**：新会话只读约 30 行索引，命中具体任务类型时再去读对应的 `playbooks/*.md`。
- **按活分册，不按 AI 分家**：规则按任务领域归档（如 `coding-and-ops.md`、`writing-and-docs.md`），一句话一条并标注日期，新规原地替换旧规。
- **双层联动交接**：喊 `交接` / `handoff` 时，在当前项目根目录保存详细现场快照 `HANDOFF.md`，同时更新全局进度总表 `projects.md`；换任意工具喊 `接手` / `pickup` 即可定位目录接着干。
- **敏感凭据防呆扫描**：内置 `amem guard` 与 `amem doctor`，检测记忆库与交接单中误写入的 API Key（`xai-...`、`sk-...`、`ghp_...`、私钥等）。

## 快速上手

需要 Python 3.9+，零第三方运行时依赖。

```bash
git clone https://github.com/Xhad709/agent-memory-kit.git
cd agent-memory-kit
python3 -m pip install -e .

# 1. 初始化中文记忆库模板（默认英文，传 --lang zh 生成中文模板）
amem init --root ~/Agent-Memory --lang zh

# 2. 将技能软链接至 Grok Build、Codex、Claude Code 与 Antigravity
#    （加 --inject-rules 会在备份原文件后自动向全局规则追加共享记忆入口）
amem link --root ~/Agent-Memory --agents grok,codex,claude,agy --inject-rules --lang zh

# 3. 运行健康检查与密钥扫描
amem doctor --root ~/Agent-Memory
```

## 四端挂载路径对照

| 工具 | 技能软链接路径 | 全局说明文件 | 检查方式 |
| :--- | :--- | :--- | :--- |
| **Grok Build (xAI)** | `~/.grok/skills/agent-memory` | `~/.grok/AGENTS.md` | 项目内运行 `grok inspect` |
| **OpenAI Codex** | `~/.codex/skills/agent-memory` | `~/.codex/AGENTS.md` | 新开会话自动加载 |
| **Claude Code** | `~/.claude/skills/agent-memory` | `~/.claude/CLAUDE.md` | 新开会话自动加载 |
| **Google Antigravity** | `~/.gemini/config/skills/agent-memory` | `~/.gemini/config/AGENTS.md` | 新开会话自动加载 |

## 日常口令

| 口令 | 作用 |
| :--- | :--- |
| **`收工`** / `wrap-up` | 提炼本轮对话中明确的新规矩写入对应 `playbooks/*.md`（句末标日期，新盖旧）；前后冲突拿不准的记入 `pending.md` 询问（最多三条），最后汇报变更条数。 |
| **`交接`** / `handoff` | 在项目根目录更新 `HANDOFF.md` 深度快照（已定决策、踩坑死路、进度、下一步），同步更新 `~/Agent-Memory/projects.md` 总表并生成一句新窗口开场白。 |
| **`接手 <项目>`** / `pickup` | 读取 `projects.md` 定位路径，按需加载项目 `HANDOFF.md` 与对应手册，不背诵冗长历史，直接承接下一步开干。 |

## 运行测试

```bash
python3 -m unittest discover -s tests -v
```

## 开源协议

[MIT](./LICENSE)
