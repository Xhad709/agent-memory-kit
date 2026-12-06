"""Allow running via `python3 -m agent_memory_kit`."""

import sys
from .cli import main

if __name__ == "__main__":
    sys.exit(main())
