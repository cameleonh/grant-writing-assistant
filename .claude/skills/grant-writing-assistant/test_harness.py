import importlib.util
from pathlib import Path
import sys
import unittest


TARGET = Path(__file__).resolve().parents[3] / ".codex" / "skills" / "grant-writing-assistant" / "scripts" / "test_harness.py"
sys.path.insert(0, str(TARGET.parent))


spec = importlib.util.spec_from_file_location("grant_writer_canonical_tests", TARGET)
if spec is None or spec.loader is None:
    raise RuntimeError(f"Cannot load canonical tests from {TARGET}")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
HarnessTests = module.HarnessTests


if __name__ == "__main__":
    unittest.main()
