# tests/test_env_utils.py
"""
Unit tests for environment utility functions in env_utils.py
"""

import os
import sys
import tempfile
import unittest
from unittest.mock import patch

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
RENPY_TOOLS_DIR = os.path.join(PROJECT_ROOT, ".renpy-tools")
if RENPY_TOOLS_DIR not in sys.path:
    sys.path.insert(0, RENPY_TOOLS_DIR)

import env_utils


class TestEnvUtils(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.project_dir = self.temp_dir.name

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_load_env_parsing(self):
        env_content = '''
# This is a comment
RENPY_SDK="C:/renpy/sdk"
RENPY_GAME_DIR='custom_game'
RENPY_TEST_TIMEOUT=45.5
    # Indented comment
KEY_WITH_SPACES =   value_with_spaces  
'''
        env_path = os.path.join(self.project_dir, ".env")
        with open(env_path, "w", encoding="utf-8") as f:
            f.write(env_content)

        env_vars = env_utils.load_env(self.project_dir)
        self.assertEqual(env_vars.get("RENPY_SDK"), "C:/renpy/sdk")
        self.assertEqual(env_vars.get("RENPY_GAME_DIR"), "custom_game")
        self.assertEqual(env_vars.get("RENPY_TEST_TIMEOUT"), "45.5")
        self.assertEqual(env_vars.get("KEY_WITH_SPACES"), "value_with_spaces")

    def test_load_env_missing_file(self):
        env_vars = env_utils.load_env(self.project_dir)
        self.assertEqual(env_vars, {})

    def test_get_sdk_dir(self):
        # 1. From local .env
        env_path = os.path.join(self.project_dir, ".env")
        with open(env_path, "w", encoding="utf-8") as f:
            f.write("RENPY_SDK=/custom/sdk/path\n")
        self.assertEqual(env_utils.get_sdk_dir(self.project_dir), "/custom/sdk/path")

        # 2. From os.environ fallback
        os.remove(env_path)
        with patch.dict(os.environ, {"RENPY_SDK": "/env/sdk/path"}):
            self.assertEqual(env_utils.get_sdk_dir(self.project_dir), "/env/sdk/path")

    def test_get_game_dir(self):
        # Default relative resolution
        game_dir = env_utils.get_game_dir(self.project_dir)
        self.assertEqual(game_dir, os.path.join(self.project_dir, "game"))

        # Absolute custom game dir in .env
        abs_game = os.path.abspath(os.path.join(self.project_dir, "my_game"))
        env_path = os.path.join(self.project_dir, ".env")
        with open(env_path, "w", encoding="utf-8") as f:
            f.write(f"RENPY_GAME_DIR={abs_game}\n")
        self.assertEqual(env_utils.get_game_dir(self.project_dir), abs_game)

    def test_get_tests_dir(self):
        tests_dir = env_utils.get_tests_dir(self.project_dir)
        self.assertEqual(tests_dir, os.path.join(self.project_dir, "game", "scripts", "tests"))

    def test_get_default_timeout(self):
        # Default timeout
        self.assertEqual(env_utils.get_default_timeout(self.project_dir), 30.0)

        # Custom timeout via .env
        env_path = os.path.join(self.project_dir, ".env")
        with open(env_path, "w", encoding="utf-8") as f:
            f.write("RENPY_TEST_TIMEOUT=60.0\n")
        self.assertEqual(env_utils.get_default_timeout(self.project_dir), 60.0)

        # Invalid float string fallback
        with open(env_path, "w", encoding="utf-8") as f:
            f.write("RENPY_TEST_TIMEOUT=invalid_number\n")
        self.assertEqual(env_utils.get_default_timeout(self.project_dir), 30.0)

    def test_get_manage_lib_dir(self):
        lib_dir = env_utils.get_manage_lib_dir(self.project_dir)
        self.assertEqual(lib_dir, os.path.join(self.project_dir, "game", "libs", "manage"))

    def test_get_sdk_paths_windows(self):
        sdk_dir = os.path.join(self.project_dir, "sdk")
        os.makedirs(os.path.join(sdk_dir, "lib", "py3-windows-x86_64"), exist_ok=True)
        with open(os.path.join(sdk_dir, "renpy.exe"), "w") as f:
            f.write("")
        with open(os.path.join(sdk_dir, "lib", "py3-windows-x86_64", "python.exe"), "w") as f:
            f.write("")

        with patch("sys.platform", "win32"):
            paths = env_utils.get_sdk_paths(sdk_dir)
            self.assertEqual(paths["renpy_exe"], os.path.join(sdk_dir, "renpy.exe"))
            self.assertEqual(paths["python_exe"], os.path.join(sdk_dir, "lib", "py3-windows-x86_64", "python.exe"))
            self.assertEqual(paths["renpy_py"], os.path.join(sdk_dir, "renpy.py"))

    def test_auto_detect_renpy_sdk(self):
        # 1. Detect from os.environ
        fake_sdk = os.path.join(self.project_dir, "fake_sdk")
        os.makedirs(fake_sdk, exist_ok=True)
        with patch.dict(os.environ, {"RENPY_SDK": fake_sdk}):
            detected = env_utils.auto_detect_renpy_sdk(self.project_dir)
            self.assertEqual(os.path.abspath(detected), os.path.abspath(fake_sdk))


if __name__ == "__main__":
    unittest.main()
