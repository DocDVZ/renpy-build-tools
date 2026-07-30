# test_static_checks.py
"""
Unit test suite for Ren'Py static analysis checkers located in game/libs/manage/static_checks.py
"""

import os
import sys
import tempfile
import unittest

# Add project root to sys.path so tests can import .renpy-tools.static_checks
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
RENPY_TOOLS_DIR = os.path.join(PROJECT_ROOT, ".renpy-tools")
if RENPY_TOOLS_DIR not in sys.path:
    sys.path.insert(0, RENPY_TOOLS_DIR)

import static_checks


class TestStaticChecks(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.project_dir = self.temp_dir.name
        self.game_dir = os.path.join(self.project_dir, "game")
        os.makedirs(self.game_dir, exist_ok=True)

    def tearDown(self):
        self.temp_dir.cleanup()

    def _create_rpy(self, filename: str, content: str) -> str:
        filepath = os.path.join(self.game_dir, filename)
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)
        return filepath

    def test_asset_integrity_case_mismatch_and_missing(self):
        # Create an actual asset on disk
        img_dir = os.path.join(self.game_dir, "images")
        os.makedirs(img_dir, exist_ok=True)
        with open(os.path.join(img_dir, "bg_room.png"), "w") as f:
            f.write("fake_image")

        # Create script referencing correct asset, case mismatch, and missing asset
        self._create_rpy("script.rpy", '''
# script.rpy
image bg_valid = "images/bg_room.png"
image bg_bad_case = "images/BG_ROOM.PNG"
image bg_missing = "images/non_existent.png"
''')

        issues = static_checks.check_asset_integrity(self.project_dir)
        checkers = [i.issue_type for i in issues]
        self.assertIn("case_mismatch", checkers)
        self.assertIn("missing_asset", checkers)
        self.assertEqual(len(issues), 2)

    def test_save_rollback_init_python_assignment(self):
        self._create_rpy("script.rpy", '''
# script.rpy
init python:
    score = 10  # Invalid dynamic state assignment inside init python
    player_name = "Hero"

default gold = 100  # Valid declaration
''')

        issues = static_checks.check_save_rollback(self.project_dir)
        self.assertTrue(any(i.issue_type == "rollback_state_assignment" for i in issues))
        self.assertTrue(any("score" in i.message for i in issues))

    def test_call_stack_flow_missing_return(self):
        self._create_rpy("script.rpy", '''
# script.rpy
label start:
    call sub_scene
    jump main_loop

label sub_scene:
    "Inside sub scene"
    jump main_loop  # Missing return statement! Call stack accumulates.

label main_loop:
    "Main loop"
    return
''')

        issues = static_checks.check_call_stack_flow(self.project_dir)
        self.assertTrue(any(i.issue_type == "call_without_return" for i in issues))
        self.assertTrue(any("sub_scene" in i.message for i in issues))

    def test_label_indentation(self):
        self._create_rpy("script.rpy", '''
# script.rpy
label start:
"Unindented dialogue line"
    return
''')

        issues = static_checks.check_label_indentation(self.project_dir)
        self.assertTrue(any(i.issue_type == "unindented_label_statement" for i in issues))

    def test_label_indentation_top_level_constructs_no_false_positives(self):
        self._create_rpy("script.rpy", '''
# script.rpy
label test_dialogue_hints:
    sci_fi_ai "If tactical engagements occur, remember the fleet maneuvers."

menu test_dialogue_hints_menu:
    sci_fi_ai "Select an option to test different modes of the dialogue hints prototype:"
    "Option 1":
        pass

screen test_screen:
    frame:
        text "Test"

init python:
    x = 10
''')

        issues = static_checks.check_label_indentation(self.project_dir)
        self.assertEqual(len(issues), 0)


    def test_label_declarations(self):
        self._create_rpy("script.rpy", '''
# script.rpy
label start:
    default level = 1  # Invalid declaration inside label
    define player_class = "Warrior"  # Invalid declaration inside label
    $ hp = 100  # Valid python assignment
    return
''')

        issues = static_checks.check_label_declarations(self.project_dir)
        issue_types = [i.issue_type for i in issues]
        self.assertEqual(issue_types.count("declaration_inside_label"), 2)

    def test_style_variables(self):
        self._create_rpy("script.rpy", '''
# script.rpy
default theme_color = "#ff0000"

style my_text:
    color theme_color  # Invalid: style uses defaulted variable evaluated at init time
''')

        issues = static_checks.check_style_variables(self.project_dir)
        self.assertTrue(any(i.issue_type == "defaulted_var_in_style" for i in issues))
        self.assertTrue(any("theme_color" in i.message for i in issues))

    def test_transform_variables(self):
        self._create_rpy("script.rpy", '''
# script.rpy
default pulse_speed = 1.5

transform bad_pulse:
    zoom pulse_speed  # Invalid: uses defaulted variable without parameter signature

transform good_pulse(speed=1.0):
    zoom speed  # Valid: uses explicit parameter
''')

        issues = static_checks.check_transform_variables(self.project_dir)
    def test_image_paths(self):
        img_dir = os.path.join(self.game_dir, "images")
        os.makedirs(img_dir, exist_ok=True)
        with open(os.path.join(img_dir, "hero.png"), "w") as f:
            f.write("hero_image")

        self._create_rpy("script.rpy", '''
# script.rpy
image bg_hero = "images/hero.png"
scene "images/HERO.PNG"  # Invalid casing
show "images/missing.png"  # Missing image
''')

        issues = static_checks.check_image_paths(self.project_dir)
        checkers = [i.issue_type for i in issues]
        self.assertIn("image_case_mismatch", checkers)
        self.assertIn("missing_image", checkers)


if __name__ == "__main__":
    unittest.main()

