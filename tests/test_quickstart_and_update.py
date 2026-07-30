# tests/test_quickstart_and_update.py
"""
Unit tests for Ren'Py Build Tools quickstart, updater, and proxy features.
"""

import os
import sys
import tempfile
import unittest

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
RENPY_TOOLS_DIR = os.path.join(PROJECT_ROOT, ".renpy-tools")
if RENPY_TOOLS_DIR not in sys.path:
    sys.path.insert(0, RENPY_TOOLS_DIR)

import env_utils
import proxy
import quickstart
import updater


class TestQuickstartAndUpdate(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.target_dir = self.temp_dir.name

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_is_renpy_project_validation(self):
        # Empty directory should fail validation
        self.assertFalse(quickstart.is_renpy_project(self.target_dir))

        # Directory with game/ folder but no .rpy files should fail
        game_dir = os.path.join(self.target_dir, "game")
        os.makedirs(game_dir, exist_ok=True)
        self.assertFalse(quickstart.is_renpy_project(self.target_dir))

        # Directory with game/ folder and script.rpy should pass
        script_path = os.path.join(game_dir, "script.rpy")
        with open(script_path, "w", encoding="utf-8") as f:
            f.write('label start:\n    "Hello world"\n')
        self.assertTrue(quickstart.is_renpy_project(self.target_dir))

    def test_quickstart_execution_with_all_flag(self):
        # Setup a dummy Ren'Py project
        game_dir = os.path.join(self.target_dir, "game")
        os.makedirs(game_dir, exist_ok=True)
        with open(os.path.join(game_dir, "script.rpy"), "w", encoding="utf-8") as f:
            f.write('label start:\n    return\n')

        # Execute quickstart with -a flag
        args = [self.target_dir, "-a"]
        quickstart.run_quickstart(args, RENPY_TOOLS_DIR)

        # Verify manage.py copied to root
        self.assertTrue(os.path.exists(os.path.join(self.target_dir, "manage.py")))

        # Verify .renpy-tools/CURRENT_VERSION created
        tools_dir = os.path.join(self.target_dir, ".renpy-tools")
        version_file = os.path.join(tools_dir, "CURRENT_VERSION")
        self.assertTrue(os.path.exists(version_file))

        with open(version_file, "r", encoding="utf-8") as f:
            ver = f.read().strip()
        self.assertTrue(len(ver) > 0)

        # Verify versioned folder created
        versioned_dir = os.path.join(tools_dir, f"rtools-{ver}")
        self.assertTrue(os.path.exists(versioned_dir))
        self.assertTrue(os.path.exists(os.path.join(versioned_dir, "proxy.py")))

        # Verify optional components copied from templates
        self.assertTrue(os.path.exists(os.path.join(self.target_dir, ".agents")))
        self.assertTrue(os.path.exists(os.path.join(self.target_dir, ".github")))
        self.assertTrue(os.path.exists(os.path.join(self.target_dir, ".githooks")))

        # Verify .env generated
        self.assertTrue(os.path.exists(os.path.join(self.target_dir, ".env")))

    def test_proxy_get_help(self):
        help_text = proxy.get_help()
        self.assertIn("quickstart", help_text)
        self.assertIn("update", help_text)
        self.assertIn("version", help_text)
        self.assertIn("check", help_text)

    def test_version_resolution(self):
        # Default repo version resolution
        ver, src = updater.get_current_version(PROJECT_ROOT)
        self.assertTrue(len(ver) > 0)


if __name__ == "__main__":
    unittest.main()
