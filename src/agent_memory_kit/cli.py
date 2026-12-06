"""Command-line interface (`amem`) for managing cross-agent shared memory."""

from __future__ import annotations

import argparse
from pathlib import Path
import sys
from typing import Sequence

from . import __version__
from .core import AGENT_TARGETS, init_vault, inspect_status, link_agents, run_doctor
from .guard import scan_path
from .templates import render_global_rules_block

DEFAULT_VAULT = "~/Agent-Memory"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="amem",
        description="Shared local memory, playbooks, and session handoffs across Grok Build, Codex, Claude Code, and Antigravity.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")

    sub = parser.add_subparsers(dest="command", required=True)

    p_init = sub.add_parser("init", help="Initialize a shared Agent-Memory vault.")
    p_init.add_argument("--root", default=DEFAULT_VAULT, help=f"Vault path (default: {DEFAULT_VAULT})")
    p_init.add_argument("--lang", choices=["en", "zh"], default="en", help="Template language (default: en)")
    p_init.add_argument("--force", action="store_true", help="Overwrite existing template files")

    p_link = sub.add_parser("link", help="Symlink the agent-memory skill into installed AI coding agents.")
    p_link.add_argument("--root", default=DEFAULT_VAULT, help=f"Vault path (default: {DEFAULT_VAULT})")
    p_link.add_argument(
        "--agents",
        default="grok,codex,claude,agy",
        help="Comma-separated agent targets: grok,codex,claude,agy",
    )
    p_link.add_argument(
        "--inject-rules",
        action="store_true",
        help="Append the shared-memory block to each selected agent's global AGENTS.md/CLAUDE.md (creates .bak backup first)",
    )
    p_link.add_argument("--lang", choices=["en", "zh"], default="en", help="Language for injected rules block")

    p_status = sub.add_parser("status", help="Show active projects, playbook rule counts, and linked agents.")
    p_status.add_argument("--root", default=DEFAULT_VAULT, help=f"Vault path (default: {DEFAULT_VAULT})")

    p_doctor = sub.add_parser("doctor", help="Check vault structure, symlinks, sandbox hints, and secret leaks.")
    p_doctor.add_argument("--root", default=DEFAULT_VAULT, help=f"Vault path (default: {DEFAULT_VAULT})")

    p_guard = sub.add_parser("guard", help="Scan a directory or file for accidental API key or token leaks.")
    p_guard.add_argument("target", nargs="?", default=DEFAULT_VAULT, help="Directory or file to scan")

    p_snippet = sub.add_parser("snippet", help="Print the global AGENTS.md / CLAUDE.md integration snippet.")
    p_snippet.add_argument("--root", default=DEFAULT_VAULT, help=f"Vault path (default: {DEFAULT_VAULT})")
    p_snippet.add_argument("--lang", choices=["en", "zh"], default="en", help="Snippet language (default: en)")

    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "init":
        res = init_vault(Path(args.root), lang=args.lang, force=args.force)
        print(f"Vault initialized at {res.root}")
        for item in res.created:
            print(f"  [created] {item.relative_to(res.root)}")
        for item in res.skipped:
            print(f"  [kept]    {item.relative_to(res.root)}")
        return 0

    if args.command == "link":
        selected = [item.strip() for item in args.agents.split(",") if item.strip()]
        try:
            results = link_agents(
                Path(args.root),
                agents=selected,
                inject_rules=args.inject_rules,
                lang=args.lang,
            )
        except (FileNotFoundError, ValueError) as exc:
            print(f"Error: {exc}", file=sys.stderr)
            return 1

        for item in results:
            print(f"[linked] {item.display_name}: {item.symlink_path} -> {item.target_path}")
            if item.rules_updated:
                bak_note = f" (backup: {item.backup_path})" if item.backup_path else ""
                print(f"         updated global rules{bak_note}")
        return 0

    if args.command == "status":
        st = inspect_status(Path(args.root))
        if not st.exists:
            print(f"Vault not found at {st.root}. Run `amem init --root {st.root}` first.", file=sys.stderr)
            return 1
        print(f"Vault: {st.root}")
        total_rules = sum(st.playbook_rule_counts.values())
        print(f"Playbooks ({total_rules} rules total):")
        for name, count in st.playbook_rule_counts.items():
            print(f"  - {name}: {count} rule(s)")
        print(f"Active projects ({len(st.projects)}):")
        for proj in st.projects:
            print(f"  - {proj}")
        print(f"Pending decisions: {st.pending_count}")
        print("Agent skill links:")
        for key, is_linked in st.linked_agents.items():
            state = "linked" if is_linked else "not linked"
            print(f"  - {AGENT_TARGETS[key].display_name}: {state}")
        return 0

    if args.command == "doctor":
        report = run_doctor(Path(args.root))
        for ok, msg in report.checks:
            prefix = "PASS" if ok else ("WARN" if msg.startswith("Advisory:") else "FAIL")
            print(f"[{prefix}] {msg}")
        for finding in report.secret_findings:
            print(f"  -> {finding.path}:{finding.line} [{finding.rule}] {finding.masked_match}")
        return 0 if report.ok else 1

    if args.command == "guard":
        target = Path(args.target).expanduser().resolve()
        findings = scan_path(target)
        if not findings:
            print(f"Clean: 0 secret patterns detected in {target}")
            return 0
        print(f"Detected {len(findings)} potential secret(s):", file=sys.stderr)
        for finding in findings:
            print(
                f"  {finding.path}:{finding.line} [{finding.rule}] {finding.masked_match}",
                file=sys.stderr,
            )
        return 1

    if args.command == "snippet":
        vault = Path(args.root).expanduser().resolve()
        print(render_global_rules_block(vault, lang=args.lang), end="")
        return 0

    return 1


if __name__ == "__main__":
    sys.exit(main())
