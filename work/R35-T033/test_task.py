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
EVIDENCE = []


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
        # Preconditions:
        # - Hardware Detector/hardware_detector.py:12-13 initializes self.hardware_profile = {}
        # - Hardware Detector/hardware_detector.py:45-55 reads psutil metrics, rounds GiB to 2 decimals,
        #   mutates self.hardware_profile in place, and returns None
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

        expected_profile = {
            "keep": "existing",
            "ram_total_gb": 8.0,
            "ram_used_gb": 3.0,
            "available_diskspace_gb": 2.5,
            "cpu_cores": 4,
            "cpu_usage_percent": 12.5,
        }
        EVIDENCE.append({
            "case": "computer_specs_fixed_sample",
            "source_anchor": "Hardware Detector/hardware_detector.py:12-13,45-55",
            "input": {
                "initial_profile": {"keep": "existing"},
                "ram_total_bytes": 8 * GIB,
                "ram_used_bytes": 3 * GIB,
                "disk_free_bytes": 5 * GIB // 2,
                "cpu_cores": 4,
                "cpu_usage_percent": 12.5,
            },
            "expected": {"returned": None, "same_dict_identity": True, "profile": expected_profile},
            "actual": {
                "returned": returned,
                "same_dict_identity": detector.hardware_profile is profile,
                "profile": dict(profile),
            },
        })
        self.assertIsNone(returned)
        self.assertIs(detector.hardware_profile, profile)
        self.assertEqual(profile, expected_profile)
        psutil.disk_usage.assert_called_once_with("/")
        psutil.cpu_count.assert_called_once_with(logical=True)

    def test_gpu_specs_match_twenty_reference_samples(self):
        # Preconditions:
        # - Hardware Detector/hardware_detector.py:12-13 initializes self.hardware_profile = {}
        # - Hardware Detector/hardware_detector.py:20-35 queries GPU 0 via pynvml, shuts down NVML,
        #   rounds GiB values to 2 decimals, updates self.hardware_profile, and returns None
        samples = []
        for index in range(20):
            with self.subTest(reference=index):
                pynvml = types.ModuleType("pynvml")
                pynvml.nvmlInit = Mock()
                pynvml.nvmlDeviceGetCount = Mock(return_value=1)
                pynvml.nvmlDeviceGetHandleByIndex = Mock(return_value=index)
                pynvml.nvmlDeviceGetName = Mock(return_value=f"GPU-{index:02d}")
                total_bytes = (index + 1) * GIB
                used_bytes = index * GIB // 2
                pynvml.nvmlDeviceGetMemoryInfo = Mock(return_value=types.SimpleNamespace(
                    total=total_bytes,
                    used=used_bytes,
                ))
                pynvml.nvmlShutdown = Mock()
                module = load_module(pynvml_module=pynvml)
                detector = module.HardwareDetector()

                returned = detector.get_gpu_specs()

                expected_profile = {
                    "gpu_name": f"GPU-{index:02d}",
                    "gpu_total_memory_gb": float(index + 1),
                    "gpu_used_memory_gb": round(index / 2, 2),
                }
                samples.append({
                    "index": index,
                    "input": {
                        "device_count": 1,
                        "gpu_name": f"GPU-{index:02d}",
                        "total_bytes": total_bytes,
                        "used_bytes": used_bytes,
                    },
                    "expected": {"returned": None, "profile": expected_profile},
                    "actual": {"returned": returned, "profile": dict(detector.hardware_profile)},
                })
                self.assertIsNone(returned)
                self.assertEqual(detector.hardware_profile, expected_profile)
                pynvml.nvmlDeviceGetHandleByIndex.assert_called_once_with(0)
                pynvml.nvmlShutdown.assert_called_once_with()
        EVIDENCE.append({
            "case": "gpu_specs_twenty_reference_samples",
            "source_anchor": "Hardware Detector/hardware_detector.py:12-13,20-35",
            "sample_count": len(samples),
            "samples": samples,
        })

    def test_no_gpu_is_reported_with_zero_memory(self):
        # Precondition: Hardware Detector/hardware_detector.py:22-26 writes "None available" and 0 memory when device_count == 0
        pynvml = types.ModuleType("pynvml")
        pynvml.nvmlInit = Mock()
        pynvml.nvmlDeviceGetCount = Mock(return_value=0)
        pynvml.nvmlDeviceGetHandleByIndex = Mock()
        module = load_module(pynvml_module=pynvml)
        detector = module.HardwareDetector()

        returned = detector.get_gpu_specs()

        expected_profile = {
            "gpu_name": "None available",
            "gpu_total_memory_gb": 0,
            "gpu_used_memory_gb": 0,
        }
        EVIDENCE.append({
            "case": "no_gpu_reported_with_zero_memory",
            "source_anchor": "Hardware Detector/hardware_detector.py:12-13,22-26",
            "input": {"device_count": 0},
            "expected": {"returned": None, "profile": expected_profile},
            "actual": {"returned": returned, "profile": dict(detector.hardware_profile)},
        })
        self.assertIsNone(returned)
        self.assertEqual(detector.hardware_profile, expected_profile)
        pynvml.nvmlDeviceGetHandleByIndex.assert_not_called()

    def test_import_does_not_start_monitor(self):
        # Precondition: Hardware Detector/hardware_detector.py:77-79 guards monitor_resources under __main__
        psutil = types.ModuleType("psutil")
        psutil.virtual_memory = Mock()
        pynvml = types.ModuleType("pynvml")
        pynvml.nvmlInit = Mock()
        pynvml.nvmlDeviceGetCount = Mock()

        load_module(psutil_module=psutil, pynvml_module=pynvml)

        actual = {
            "virtual_memory_calls": psutil.virtual_memory.call_count,
            "nvml_init_calls": pynvml.nvmlInit.call_count,
            "nvml_count_calls": pynvml.nvmlDeviceGetCount.call_count,
        }
        expected = {"virtual_memory_calls": 0, "nvml_init_calls": 0, "nvml_count_calls": 0}
        EVIDENCE.append({
            "case": "import_does_not_start_monitor",
            "source_anchor": "Hardware Detector/hardware_detector.py:77-79",
            "input": {"import_name": "hardware_detector_under_test"},
            "expected": expected,
            "actual": actual,
        })
        self.assertEqual(actual, expected)


if __name__ == "__main__":
    unittest.main()
