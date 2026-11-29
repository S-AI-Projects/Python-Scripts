import importlib.util
import json
import importlib.metadata
import platform
import sys
import unittest
from pathlib import Path

TASK_DIR = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("wallpaper_changer_task_tests", TASK_DIR / "test_task.py")
tests = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = tests
spec.loader.exec_module(tests)
suite = unittest.defaultTestLoader.loadTestsFromModule(tests)
result = unittest.TextTestRunner(verbosity=2).run(suite)
evidence = {
    "task": "R35-T034",
    "command": "python3 work/R35-T034/check.py",
    "tool_versions": {
        "python": platform.python_version(),
        "test_framework": "unittest (standard library)",
        "Pillow": importlib.metadata.version("Pillow"),
    },
    "test_count": result.testsRun,
    "nonzero_test_count": len(result.failures) + len(result.errors),
    "cases": tests.EVIDENCE,
}
(TASK_DIR / "evidence.json").write_text(json.dumps(evidence, indent=2) + "\n")
raise SystemExit(0 if result.wasSuccessful() else 1)
