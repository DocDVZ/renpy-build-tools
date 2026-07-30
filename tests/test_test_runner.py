# tests/test_test_runner.py
"""
Unit tests for Ren'Py test suite discovery and test runner commands in proxy.py
"""

import os
import sys
import tempfile
import unittest
from unittest.mock import MagicMock, patch

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
RENPY_TOOLS_DIR = os.path.join(PROJECT_ROOT, ".renpy-tools")
if RENPY_TOOLS_DIR not in sys.path:
    sys.path.insert(0, RENPY_TOOLS_DIR)

import proxy


class TestTestRunner(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.project_dir = self.temp_dir.name
        self.tests_dir = os.path.join(self.project_dir, "game", "scripts", "tests")
        os.makedirs(self.tests_dir, exist_ok=True)

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_discover_test_suites(self):
        # Create test files with testsuite definitions
        suite1_path = os.path.join(self.tests_dir, "unit_tests.rpy")
        suite2_path = os.path.join(self.tests_dir, "e2e_flow_tests.rpy")

        with open(suite1_path, "w", encoding="utf-8") as f:
            f.write("testsuite unit_inventory:\n    'Test item creation'\n")

        with open(suite2_path, "w", encoding="utf-8") as f:
            f.write("testsuite e2e_ui_dialogue:\n    'Test dialogue window'\n")

        # Discover all suites
        all_suites = proxy.discover_test_suites(self.project_dir, exclude_e2e=False)
        self.assertIn("unit_inventory", all_suites)
        self.assertIn("e2e_ui_dialogue", all_suites)

        # Discover excluding E2E
        non_e2e_suites = proxy.discover_test_suites(self.project_dir, exclude_e2e=True)
        self.assertIn("unit_inventory", non_e2e_suites)
        self.assertNotIn("e2e_ui_dialogue", non_e2e_suites)

    def test_cmd_test_single_success(self):
        fake_stdout = [
            "[rpytest] [exc] - test_item_add\n",
            "[rpytest] [exc] - test_item_add (0.05 s)\n",
            "[rpytest] Status: PASSED\n"
        ]

        mock_proc = MagicMock()
        mock_proc.stdout.readline.side_effect = fake_stdout + ['']
        mock_proc.wait.return_value = 0

        with patch("subprocess.Popen", return_value=mock_proc):
            with patch("env_utils.get_sdk_paths") as mock_paths:
                mock_paths.return_value = {
                    "renpy_exe": "renpy.exe",
                    "python_exe": "python.exe",
                    "renpy_py": "renpy.py"
                }
                success = proxy.cmd_test_single("unit_inventory", self.project_dir, silent=True)
                self.assertTrue(success)

    def test_cmd_test_single_failure(self):
        fake_stdout = [
            "[rpytest] [exc] - test_item_fail\n",
            "AssertionError: Expected 10 got 5\n",
            "[rpytest] [exc] - test_item_fail (0.02 s)\n",
            "[rpytest] Status: FAILED\n"
        ]

        mock_proc = MagicMock()
        mock_proc.stdout.readline.side_effect = fake_stdout + ['']
        mock_proc.wait.return_value = 1

        with patch("subprocess.Popen", return_value=mock_proc):
            with patch("env_utils.get_sdk_paths") as mock_paths:
                mock_paths.return_value = {
                    "renpy_exe": "renpy.exe",
                    "python_exe": "python.exe",
                    "renpy_py": "renpy.py"
                }
                success = proxy.cmd_test_single("unit_inventory", self.project_dir, silent=True)
                self.assertFalse(success)

    def test_cmd_test_args_parsing(self):
        with patch("proxy.cmd_test_single", return_value=True) as mock_single:
            proxy.cmd_test(["custom_suite", "-s", "--no-kill", "-t", "15.0"], self.project_dir)
            mock_single.assert_called_once_with(
                "custom_suite",
                self.project_dir,
                no_kill=True,
                timeout=15.0,
                silent=True
            )


if __name__ == "__main__":
    unittest.main()
