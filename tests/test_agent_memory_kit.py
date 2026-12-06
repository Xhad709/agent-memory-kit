"""Unit tests for agent-memory-kit."""

from __future__ import annotations

from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from agent_memory_kit.cli import main as cli_main
from agent_memory_kit.core import init_vault, inspect_status, link_agents, run_doctor
from agent_memory_kit.guard import scan_path, scan_text


class AgentMemoryKitTests(unittest.TestCase):
    def test_init_vault_en_and_idempotency(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            vault = Path(tmp) / "Agent-Memory"
            first = init_vault(vault, lang="en")
            self.assertEqual(len(first.created), 7)
            self.assertEqual(len(first.skipped), 0)
            self.assertTrue((vault / "INDEX.md").is_file())
            self.assertTrue((vault / "skills" / "agent-memory" / "SKILL.md").is_file())

            # Modify about-me.md and confirm re-running init without --force preserves it
            about = vault / "about-me.md"
            about.write_text("# Custom Profile\n", encoding="utf-8")
            second = init_vault(vault, lang="en", force=False)
            self.assertEqual(len(second.created), 0)
            self.assertEqual(len(second.skipped), 7)
            self.assertEqual(about.read_text(encoding="utf-8"), "# Custom Profile\n")

    def test_init_vault_zh_and_status_parsing(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            vault = base / "Agent-Memory"
            fake_home = base / "home"
            fake_home.mkdir()

            init_vault(vault, lang="zh")
            st = inspect_status(vault, home=fake_home)
            self.assertTrue(st.exists)
            self.assertEqual(len(st.projects), 1)
            self.assertEqual(st.playbook_rule_counts["coding-and-ops.md"], 3)
            self.assertEqual(st.playbook_rule_counts["writing-and-docs.md"], 2)
            self.assertEqual(st.pending_count, 0)
            self.assertTrue(all(not linked for linked in st.linked_agents.values()))

    def test_link_all_four_agents_and_backup_rules(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            vault = base / "Agent-Memory"
            fake_home = base / "home"
            (fake_home / ".codex").mkdir(parents=True)
            codex_rules = fake_home / ".codex" / "AGENTS.md"
            codex_rules.write_text("# Existing Rules\n\n- Keep tests fast.\n", encoding="utf-8")

            init_vault(vault, lang="en")
            results = link_agents(
                vault,
                agents=["grok", "codex", "claude", "agy"],
                home=fake_home,
                inject_rules=True,
                lang="en",
            )
            self.assertEqual(len(results), 4)

            # Verify Grok Build, Codex, Claude Code, and Antigravity symlinks
            self.assertTrue((fake_home / ".grok" / "skills" / "agent-memory" / "SKILL.md").is_file())
            self.assertTrue((fake_home / ".codex" / "skills" / "agent-memory" / "SKILL.md").is_file())
            self.assertTrue((fake_home / ".claude" / "skills" / "agent-memory" / "SKILL.md").is_file())
            self.assertTrue((fake_home / ".gemini" / "config" / "skills" / "agent-memory" / "SKILL.md").is_file())

            # Verify backup was created before modifying existing ~/.codex/AGENTS.md
            backups = list((fake_home / ".codex").glob("AGENTS.md.*.bak"))
            self.assertEqual(len(backups), 1)
            self.assertIn("## Shared Memory", codex_rules.read_text(encoding="utf-8"))

            # Re-running inject_rules is idempotent
            repeat = link_agents(vault, agents=["codex"], home=fake_home, inject_rules=True, lang="en")
            self.assertFalse(repeat[0].rules_updated)

            report = run_doctor(vault, home=fake_home)
            self.assertTrue(report.ok)

    def test_secret_guard_catches_api_keys(self) -> None:
        sample = (
            "Normal note line\n"
            "GROK_API_KEY=xai-ABCDEFGHIJKLMNOPQRSTUVWXYZ123456\n"
            "OPENAI_API_KEY=sk-proj-abcdefghijklmnopqrstuvwxyz123456\n"
        )
        findings = scan_text(sample, source="projects.md")
        rules = {f.rule for f in findings}
        self.assertIn("xai-api-key", rules)
        self.assertIn("openai-or-anthropic-key", rules)

        with tempfile.TemporaryDirectory() as tmp:
            vault = Path(tmp) / "vault"
            init_vault(vault)
            self.assertEqual(scan_path(vault), [])
            (vault / "projects.md").write_text("Token: ghp_1234567890abcdefghijklmnopqrstuv\n", encoding="utf-8")
            self.assertEqual(cli_main(["guard", str(vault)]), 1)


if __name__ == "__main__":
    unittest.main()
