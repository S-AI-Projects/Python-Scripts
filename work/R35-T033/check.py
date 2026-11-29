"""Run the R35-T033 contract tests and write evidence.json."""
import importlib.util
import json
import platform
import sys
import unittest
from pathlib import Path

TASK_DIR = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("hardware_detector_task_tests", TASK_DIR / "test_task.py")
tests = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = tests
spec.loader.exec_module(tests)
suite = unittest.defaultTestLoader.loadTestsFromModule(tests)
result = unittest.TextTestRunner(verbosity=2).run(suite)
evidence = {
    "task": "R35-T033",
    "command": "python3 work/R35-T033/check.py",
    "tool_versions": {
        "python": platform.python_version(),
        "test_framework": "unittest (standard library)",
    },
    "test_count": result.testsRun,
    "failure_count": len(result.failures) + len(result.errors),
    "cases": tests.EVIDENCE,
}
(TASK_DIR / "evidence.json").write_text(json.dumps(evidence, indent=2) + "\n")
raise SystemExit(0 if result.wasSuccessful() else 1)
