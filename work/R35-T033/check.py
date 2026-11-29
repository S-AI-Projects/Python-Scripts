"""Run the R35-T033 contract tests."""
from pathlib import Path
import unittest


if __name__ == "__main__":
    task_dir = Path(__file__).resolve().parent
    suite = unittest.defaultTestLoader.discover(
        start_dir=str(task_dir),
        pattern="test_task.py",
        top_level_dir=str(task_dir),
    )
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    raise SystemExit(0 if result.wasSuccessful() else 1)
