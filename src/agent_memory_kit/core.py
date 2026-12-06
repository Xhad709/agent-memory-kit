"""Core vault scaffolding, multi-agent symlink management, status inspection, and doctor checks."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from pathlib import Path
import re
import shutil
from typing import Dict, Iterable, List, Mapping, Sequence

from .guard import SecretFinding, scan_path
from .templates import render_global_rules_block, render_vault_templates


@dataclass(frozen=True)
class AgentTarget:
    key: str
    display_name: str
    skills_rel_dir: str
    rules_rel_path: str


AGENT_TARGETS: Dict[str, AgentTarget] = {
    "grok": AgentTarget(
        key="grok",
        display_name="Grok Build (xAI)",
        skills_rel_dir=".grok/skills",
        rules_rel_path=".grok/AGENTS.md",
    ),
    "codex": AgentTarget(
        key="codex",
        display_name="OpenAI Codex",
        skills_rel_dir=".codex/skills",
        rules_rel_path=".codex/AGENTS.md",
    ),
    "claude": AgentTarget(
        key="claude",
        display_name="Claude Code",
        skills_rel_dir=".claude/skills",
        rules_rel_path=".claude/CLAUDE.md",
    ),
    "agy": AgentTarget(
        key="agy",
        display_name="Google Antigravity",
        skills_rel_dir=".gemini/config/skills",
        rules_rel_path=".gemini/config/AGENTS.md",
    ),
}

REQUIRED_VAULT_FILES: tuple[str, ...] = (
    "INDEX.md",
    "about-me.md",
    "projects.md",
    "pending.md",
    "skills/agent-memory/SKILL.md",
)


@dataclass
class InitResult:
    root: Path
    created: List[Path] = field(default_factory=list)
    skipped: List[Path] = field(default_factory=list)


@dataclass
class LinkResult:
    agent: str
    display_name: str
    symlink_path: Path
    target_path: Path
    rules_updated: bool = False
    backup_path: Path | None = None


@dataclass
class VaultStatus:
    root: Path
    exists: bool
    projects: List[str]
    playbook_rule_counts: Dict[str, int]
    pending_count: int
    linked_agents: Dict[str, bool]


@dataclass
class DoctorReport:
    ok: bool
    checks: List[tuple[bool, str]]
    secret_findings: List[SecretFinding]


def init_vault(root: Path, lang: str = "en", force: bool = False) -> InitResult:
    """Create a shared memory vault at `root` without clobbering existing files unless `force=True`."""
    resolved_root = root.expanduser().resolve()
    templates = render_vault_templates(resolved_root, lang=lang)
    result = InitResult(root=resolved_root)

    for rel_path, content in templates.items():
        dest = resolved_root / rel_path
        dest.parent.mkdir(parents=True, exist_ok=True)
        if dest.exists() and not force:
            result.skipped.append(dest)
            continue
        dest.write_text(content, encoding="utf-8")
        result.created.append(dest)

    return result


def link_agents(
    root: Path,
    agents: Sequence[str] | None = None,
    home: Path | None = None,
    inject_rules: bool = False,
    lang: str = "en",
) -> List[LinkResult]:
    """Symlink `skills/agent-memory` into selected AI coding agents and optionally append global rules."""
    resolved_root = root.expanduser().resolve()
    skill_src = resolved_root / "skills" / "agent-memory"
    if not (skill_src / "SKILL.md").is_file():
        raise FileNotFoundError(
            f"Skill file missing at {skill_src / 'SKILL.md'}. Run `amem init --root {resolved_root}` first."
        )

    user_home = (home or Path.home()).expanduser().resolve()
    selected = list(agents) if agents else list(AGENT_TARGETS.keys())
    results: List[LinkResult] = []

    for key in selected:
        if key not in AGENT_TARGETS:
            raise ValueError(f"Unknown agent '{key}'. Supported: {', '.join(AGENT_TARGETS)}")
        target = AGENT_TARGETS[key]
        skills_dir = user_home / target.skills_rel_dir
        skills_dir.mkdir(parents=True, exist_ok=True)
        link_path = skills_dir / "agent-memory"

        if link_path.is_symlink() or link_path.exists():
            if link_path.is_dir() and not link_path.is_symlink():
                shutil.rmtree(link_path)
            else:
                link_path.unlink()
        link_path.symlink_to(skill_src)

        rules_updated = False
        backup_path: Path | None = None
        if inject_rules:
            rules_file = user_home / target.rules_rel_path
            rules_updated, backup_path = _append_rules_idempotent(
                rules_file=rules_file,
                vault_root=resolved_root,
                lang=lang,
            )

        results.append(
            LinkResult(
                agent=key,
                display_name=target.display_name,
                symlink_path=link_path,
                target_path=skill_src,
                rules_updated=rules_updated,
                backup_path=backup_path,
            )
        )

    return results


def _append_rules_idempotent(
    rules_file: Path,
    vault_root: Path,
    lang: str,
) -> tuple[bool, Path | None]:
    rules_file.parent.mkdir(parents=True, exist_ok=True)
    block = render_global_rules_block(vault_root, lang=lang)
    stamp = date.today().strftime("%Y%m%d")

    if rules_file.exists():
        existing = rules_file.read_text(encoding="utf-8")
        if str(vault_root) in existing or "Agent-Memory" in existing:
            return False, None
        backup = rules_file.with_name(f"{rules_file.name}.{stamp}.bak")
        if not backup.exists():
            shutil.copy2(rules_file, backup)
        separator = "\n" if existing.endswith("\n") else "\n\n"
        rules_file.write_text(f"{existing}{separator}{block}", encoding="utf-8")
        return True, backup

    rules_file.write_text(f"# {rules_file.name}\n\n{block}", encoding="utf-8")
    return True, None


def inspect_status(root: Path, home: Path | None = None) -> VaultStatus:
    """Parse active projects, playbook rule counts, pending queue, and agent link health."""
    resolved_root = root.expanduser().resolve()
    user_home = (home or Path.home()).expanduser().resolve()
    skill_src = resolved_root / "skills" / "agent-memory"

    linked: Dict[str, bool] = {}
    for key, target in AGENT_TARGETS.items():
        candidate = user_home / target.skills_rel_dir / "agent-memory"
        try:
            linked[key] = candidate.is_symlink() and candidate.resolve() == skill_src.resolve()
        except OSError:
            linked[key] = False

    if not resolved_root.is_dir():
        return VaultStatus(
            root=resolved_root,
            exists=False,
            projects=[],
            playbook_rule_counts={},
            pending_count=0,
            linked_agents=linked,
        )

    projects = _parse_h2_headings(resolved_root / "projects.md")
    playbook_counts: Dict[str, int] = {}
    playbooks_dir = resolved_root / "playbooks"
    if playbooks_dir.is_dir():
        for md_file in sorted(playbooks_dir.glob("*.md")):
            playbook_counts[md_file.name] = _count_markdown_bullets(md_file)

    pending_count = _count_markdown_bullets(resolved_root / "pending.md")
    return VaultStatus(
        root=resolved_root,
        exists=True,
        projects=projects,
        playbook_rule_counts=playbook_counts,
        pending_count=pending_count,
        linked_agents=linked,
    )


def run_doctor(root: Path, home: Path | None = None) -> DoctorReport:
    """Validate vault files, symlinks, sandbox hints, and run secret leak detection."""
    resolved_root = root.expanduser().resolve()
    user_home = (home or Path.home()).expanduser().resolve()
    checks: List[tuple[bool, str]] = []

    if not resolved_root.is_dir():
        checks.append((False, f"Vault directory does not exist: {resolved_root}"))
        return DoctorReport(ok=False, checks=checks, secret_findings=[])

    checks.append((True, f"Vault directory found: {resolved_root}"))
    for rel in REQUIRED_VAULT_FILES:
        exists = (resolved_root / rel).is_file()
        checks.append((exists, f"Required file `{rel}` {'present' if exists else 'MISSING'}"))

    skill_src = (resolved_root / "skills" / "agent-memory").resolve()
    linked_any = False
    for key, target in AGENT_TARGETS.items():
        link = user_home / target.skills_rel_dir / "agent-memory"
        if link.is_symlink():
            if link.resolve() == skill_src:
                linked_any = True
                checks.append((True, f"{target.display_name}: skill symlink OK ({link})"))
            else:
                checks.append((False, f"{target.display_name}: symlink points elsewhere ({link} -> {link.resolve()})"))

    if not linked_any:
        checks.append((False, "No agent skill symlinks detected yet (run `amem link`)"))

    codex_cfg = user_home / ".codex" / "config.toml"
    if codex_cfg.is_file():
        cfg_text = codex_cfg.read_text(encoding="utf-8", errors="ignore")
        has_writable = str(resolved_root) in cfg_text and "writable_roots" in cfg_text
        checks.append(
            (
                has_writable,
                "Codex `writable_roots` includes vault"
                if has_writable
                else f"Advisory: add `{resolved_root}` to `sandbox_workspace_write.writable_roots` in ~/.codex/config.toml",
            )
        )

    findings = scan_path(resolved_root)
    if findings:
        checks.append((False, f"Secret guard detected {len(findings)} potential credential leak(s)"))
    else:
        checks.append((True, "Secret guard passed (0 credentials detected)"))

    hard_ok = all(ok for ok, msg in checks if not msg.startswith("Advisory:")) and not findings
    return DoctorReport(ok=hard_ok, checks=checks, secret_findings=findings)


def _parse_h2_headings(md_path: Path) -> List[str]:
    if not md_path.is_file():
        return []
    headings: List[str] = []
    for line in md_path.read_text(encoding="utf-8").splitlines():
        match = re.match(r"^##\s+(.+?)\s*$", line)
        if match:
            headings.append(match.group(1))
    return headings


def _count_markdown_bullets(md_path: Path) -> int:
    if not md_path.is_file():
        return 0
    return sum(
        1
        for line in md_path.read_text(encoding="utf-8").splitlines()
        if re.match(r"^\s*-\s+\S+", line)
    )
