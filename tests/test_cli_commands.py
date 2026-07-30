# tests/test_cli_commands.py
"""
Unit and integration tests for proxy CLI commands in proxy.py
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


class TestCLICommands(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.project_dir = self.temp_dir.name
        self.game_dir = os.path.join(self.project_dir, "game")
        os.makedirs(self.game_dir, exist_ok=True)

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_cmd_bump_minor(self):
        # Setup VERSION, README.md, and script.rpy in sandbox
        version_file = os.path.join(self.project_dir, "VERSION")
        with open(version_file, "w", encoding="utf-8") as f:
            f.write("1.2\n")

        readme_file = os.path.join(self.project_dir, "README.md")
        with open(readme_file, "w", encoding="utf-8") as f:
            f.write("# Ren'Py Build Tools v1.2 🚀\n[![Version: 1.2](https://img.shields.io/badge/version-1.2%20%2820260101%29-blue.svg?style=flat-square)](README.md)\n")

        script_file = os.path.join(self.game_dir, "script.rpy")
        with open(script_file, "w", encoding="utf-8") as f:
            f.write('define config.version = "1.2"\nlabel start:\n    return\n')

        proxy.cmd_bump("minor", project_dir=self.project_dir)

        with open(version_file, "r", encoding="utf-8") as f:
            new_ver = f.read().strip()
        self.assertEqual(new_ver, "1.3")

        with open(readme_file, "r", encoding="utf-8") as f:
            readme_content = f.read()
        self.assertIn("# Ren'Py Build Tools v1.3 🚀", readme_content)

        with open(script_file, "r", encoding="utf-8") as f:
            script_content = f.read()
        self.assertIn('define config.version = "1.3"', script_content)

    def test_cmd_bump_major_patch_explicit(self):
        version_file = os.path.join(self.project_dir, "VERSION")
        with open(version_file, "w", encoding="utf-8") as f:
            f.write("1.2.3\n")

        # Test major bump
        proxy.cmd_bump("major", project_dir=self.project_dir)
        with open(version_file, "r", encoding="utf-8") as f:
            self.assertEqual(f.read().strip(), "2.0")

        # Test patch bump
        with open(version_file, "w", encoding="utf-8") as f:
            f.write("2.0.0\n")
        proxy.cmd_bump("patch", project_dir=self.project_dir)
        with open(version_file, "r", encoding="utf-8") as f:
            self.assertEqual(f.read().strip(), "2.0.1")

        # Test explicit custom version
        proxy.cmd_bump("3.5.0", project_dir=self.project_dir)
        with open(version_file, "r", encoding="utf-8") as f:
            self.assertEqual(f.read().strip(), "3.5.0")

    def test_cmd_clean(self):
        # Create compiled files and ignored directory files
        compiled_file1 = os.path.join(self.game_dir, "script.rpyc")
        compiled_file2 = os.path.join(self.game_dir, "gui.pyc")
        git_compiled = os.path.join(self.project_dir, ".git", "test.rpyc")

        os.makedirs(os.path.join(self.project_dir, ".git"), exist_ok=True)
        with open(compiled_file1, "w") as f:
            f.write("compiled_data_1")
        with open(compiled_file2, "w") as f:
            f.write("compiled_data_2")
        with open(git_compiled, "w") as f:
            f.write("git_data")

        proxy.cmd_clean(verbose=True, project_dir=self.project_dir)

        self.assertFalse(os.path.exists(compiled_file1))
        self.assertFalse(os.path.exists(compiled_file2))
        self.assertTrue(os.path.exists(git_compiled))  # Ignored dir preserved

    def test_cmd_verify(self):
        # Create valid environment paths for Windows, Linux, and macOS
        env_file = os.path.join(self.project_dir, ".env")
        with open(env_file, "w", encoding="utf-8") as f:
            f.write("RENPY_SDK=" + self.project_dir + "\n")
        with open(os.path.join(self.project_dir, "renpy.py"), "w") as f:
            f.write("")
        with open(os.path.join(self.project_dir, "renpy.exe"), "w") as f:
            f.write("")
        with open(os.path.join(self.project_dir, "renpy.sh"), "w") as f:
            f.write("")
        mac_bin_dir = os.path.join(self.project_dir, "Ren'Py.app", "Contents", "MacOS")
        os.makedirs(mac_bin_dir, exist_ok=True)
        with open(os.path.join(mac_bin_dir, "Ren'Py"), "w") as f:
            f.write("")

        # cmd_verify should succeed without exiting
        proxy.cmd_verify(self.project_dir)

    def test_cmd_verify_missing_sdk_raises_exit(self):
        env_file = os.path.join(self.project_dir, ".env")
        with open(env_file, "w", encoding="utf-8") as f:
            f.write("RENPY_SDK=" + os.path.join(self.project_dir, "non_existent_sdk") + "\n")

        with self.assertRaises(SystemExit) as cm:
            proxy.cmd_verify(self.project_dir)
        self.assertEqual(cm.exception.code, 1)

    def test_cmd_setup(self):
        with patch("subprocess.run") as mock_subproc:
            mock_subproc.return_value = MagicMock(returncode=0)
            with patch("proxy.cmd_verify") as mock_verify:
                proxy.cmd_setup(["--skip-hooks"], self.project_dir)
                mock_verify.assert_called_once_with(self.project_dir)

    def test_cmd_warp_missing_args(self):
        with self.assertRaises(SystemExit) as cm:
            proxy.run_command("warp", [], project_dir=self.project_dir)
        self.assertEqual(cm.exception.code, 1)

    def test_cmd_run_and_lint_and_warp(self):
        with patch("subprocess.run") as mock_subproc:
            mock_subproc.return_value = MagicMock(returncode=0)
            with patch("env_utils.get_sdk_paths") as mock_paths:
                mock_paths.return_value = {
                    "renpy_exe": "renpy.exe",
                    "python_exe": "python.exe",
                    "renpy_py": "renpy.py"
                }
                proxy.cmd_run(self.project_dir)
                proxy.cmd_lint(self.project_dir)
                proxy.cmd_warp("script.rpy:10", self.project_dir)
                self.assertEqual(mock_subproc.call_count, 3)

    def test_cmd_check(self):
        with patch("static_checks.run_all_checks") as mock_checks:
            mock_checks.return_value = []
            proxy.cmd_check(self.project_dir)
            mock_checks.assert_called_once()

    def test_unknown_command_raises_exit(self):
        with self.assertRaises(SystemExit) as cm:
            proxy.run_command("unknown_action_xyz", [], project_dir=self.project_dir)
        self.assertEqual(cm.exception.code, 1)


if __name__ == "__main__":
    unittest.main()
