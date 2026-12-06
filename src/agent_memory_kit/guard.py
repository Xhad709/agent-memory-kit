"""Secret and credential leak guard for memory vaults and handoff snapshots."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import re
from typing import Iterable, List

SECRET_RULES: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("xai-api-key", re.compile(r"\bxai-[A-Za-z0-9_-]{20,}\b")),
    ("openai-or-anthropic-key", re.compile(r"\bsk-(?:proj-|ant-)?[A-Za-z0-9_-]{20,}\b")),
    ("github-token", re.compile(r"\b(?:gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{22,})\b")),
    ("aws-access-key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("private-key-block", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |PGP )?PRIVATE KEY-----")),
    ("slack-token", re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{10,}\b")),
)


@dataclass(frozen=True)
class SecretFinding:
    path: Path
    line: int
    rule: str
    masked_match: str


def _mask(token: str) -> str:
    if len(token) <= 8:
        return "***"
    return f"{token[:4]}...{token[-3:]}"


def scan_text(text: str, source: Path | str = "<memory>") -> List[SecretFinding]:
    """Scan text for high-confidence API keys, tokens, and private keys."""
    src_path = Path(source)
    findings: List[SecretFinding] = []
    for idx, raw_line in enumerate(text.splitlines(), start=1):
        for rule_name, pattern in SECRET_RULES:
            for match in pattern.finditer(raw_line):
                findings.append(
                    SecretFinding(
                        path=src_path,
                        line=idx,
                        rule=rule_name,
                        masked_match=_mask(match.group(0)),
                    )
                )
    return findings


def _iter_text_files(target: Path) -> Iterable[Path]:
    if target.is_file():
        yield target
        return
    for item in sorted(target.rglob("*")):
        if not item.is_file():
            continue
        if any(part.startswith(".git") or part == "__pycache__" for part in item.parts):
            continue
        if item.suffix.lower() in {".md", ".txt", ".toml", ".json", ".yaml", ".yml"}:
            yield item


def scan_path(target: Path) -> List[SecretFinding]:
    """Recursively scan Markdown and config files under target for leaked secrets."""
    findings: List[SecretFinding] = []
    for file_path in _iter_text_files(target):
        try:
            content = file_path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        findings.extend(scan_text(content, source=file_path))
    return findings
