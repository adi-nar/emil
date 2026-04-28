"""Test configuration for Emil-Argos."""

import sys
from pathlib import Path

# Add src to path for imports
src_path = Path(__file__).parent.parent / "src"
sys.path.insert(0, str(src_path))

# Test fixtures path
FIXTURES_PATH = Path(__file__).parent / "fixtures"
