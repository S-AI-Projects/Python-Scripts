"""Contract tests for Hardware Detector task R35-T033."""
import importlib.util
import sys
import types
import unittest
from pathlib import Path
from unittest.mock import Mock


GIB = 1024 ** 3
ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "Hardware Detector" / "hardware_detector.py"


def load_module(psutil_module=None, pynvml_module=None):
    psutil_stub = psutil_module or types.ModuleType("psutil")
    pynvml_stub = pynvml_module or types.ModuleType("pynvml")
    spec = importlib.util.spec_from_file_location("hardware_detector_under_test", SOURCE)
    module = importlib.util.module_from_spec(spec)
    saved = {name: sys.modules.get(name) for name in ("psutil", "pynvml")}
    sys.modules["psutil"] = psutil_stub
    sys.modules["pynvml"] = pynvml_stub
    try:
        spec.loader.exec_module(module)
    finally:
        for name, prior in saved.items():
            if prior is None:
                sys.modules.pop(name, None)
            else:
                sys.modules[name] = prior
    return module


class HardwareDetectorContractTests(unittest.TestCase):
    def test_computer_specs_match_fixed_sample_and_update_existing_profile(self):
        psutil = types.ModuleType("psutil")
        psutil.virtual_memory = Mock(return_value=types.SimpleNamespace(total=8 * GIB, used=3 * GIB))
        psutil.disk_usage = Mock(return_value=types.SimpleNamespace(free=5 * GIB // 2))
        psutil.cpu_count = Mock(return_value=4)
        psutil.cpu_percent = Mock(return_value=12.5)
        module = load_module(psutil_module=psutil)
        detector = module.HardwareDetector()
        profile = detector.hardware_profile
        profile["keep"] = "existing"

        returned = detector.get_computer_specs()

        self.assertIsNone(returned)
        self.assertIs(detector.hardware_profile, profile)
        self.assertEqual(profile, {
            "keep": "existing",
            "ram_total_gb": 8.0,
            "ram_used_gb": 3.0,
            "available_diskspace_gb": 2.5,
            "cpu_cores": 4,
            "cpu_usage_percent": 12.5,
        })
        psutil.disk_usage.assert_called_once_with("/")
        psutil.cpu_count.assert_called_once_with(logical=True)

    def test_gpu_specs_match_twenty_reference_samples(self):
        for index in range(20):
            with self.subTest(reference=index):
                pynvml = types.ModuleType("pynvml")
                pynvml.nvmlInit = Mock()
                pynvml.nvmlDeviceGetCount = Mock(return_value=1)
                pynvml.nvmlDeviceGetHandleByIndex = Mock(return_value=index)
                pynvml.nvmlDeviceGetName = Mock(return_value=f"GPU-{index:02d}")
                pynvml.nvmlDeviceGetMemoryInfo = Mock(return_value=types.SimpleNamespace(
                    total=(index + 1) * GIB,
                    used=index * GIB // 2,
                ))
                pynvml.nvmlShutdown = Mock()
                module = load_module(pynvml_module=pynvml)
                detector = module.HardwareDetector()

                returned = detector.get_gpu_specs()

                self.assertIsNone(returned)
                self.assertEqual(detector.hardware_profile, {
                    "gpu_name": f"GPU-{index:02d}",
                    "gpu_total_memory_gb": float(index + 1),
                    "gpu_used_memory_gb": round(index / 2, 2),
                })
                pynvml.nvmlDeviceGetHandleByIndex.assert_called_once_with(0)
                pynvml.nvmlShutdown.assert_called_once_with()

    def test_no_gpu_is_reported_with_zero_memory(self):
        pynvml = types.ModuleType("pynvml")
        pynvml.nvmlInit = Mock()
        pynvml.nvmlDeviceGetCount = Mock(return_value=0)
        pynvml.nvmlShutdown = Mock()
        module = load_module(pynvml_module=pynvml)
        detector = module.HardwareDetector()

        detector.get_gpu_specs()

        self.assertEqual(detector.hardware_profile, {
            "gpu_name": "None available",
            "gpu_total_memory_gb": 0,
            "gpu_used_memory_gb": 0,
        })
        pynvml.nvmlDeviceGetHandleByIndex = Mock()
        pynvml.nvmlDeviceGetHandleByIndex.assert_not_called()

    def test_import_does_not_start_monitor(self):
        psutil = types.ModuleType("psutil")
        psutil.virtual_memory = Mock()
        pynvml = types.ModuleType("pynvml")
        pynvml.nvmlInit = Mock()
        pynvml.nvmlDeviceGetCount = Mock()

        load_module(psutil_module=psutil, pynvml_module=pynvml)

        psutil.virtual_memory.assert_not_called()
        pynvml.nvmlInit.assert_not_called()
        pynvml.nvmlDeviceGetCount.assert_not_called()


if __name__ == "__main__":
    unittest.main()
