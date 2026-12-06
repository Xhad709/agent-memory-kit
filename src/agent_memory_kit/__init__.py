"""Cross-agent local memory, playbooks, and session handoff toolkit."""

__version__ = "0.1.0"

from .core import (
    AGENT_TARGETS,
    VaultStatus,
    init_vault,
    inspect_status,
    link_agents,
    run_doctor,
)
from .guard import SecretFinding, scan_path, scan_text

__all__ = [
    "__version__",
    "AGENT_TARGETS",
    "SecretFinding",
    "VaultStatus",
    "init_vault",
    "inspect_status",
    "link_agents",
    "run_doctor",
    "scan_path",
    "scan_text",
]
