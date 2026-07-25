# examples/test_example.rpy
"""
Example Ren'Py Automated Test Suite.
Demonstrates unit tests, save/rollback testing, and spatial E2E screen UI testing.

To use this file in your project:
Copy it into your game directory at: game/scripts/tests/test_example.rpy
"""

# -----------------------------------------------------------------------------
# 1. Standard Logic / Unit Testsuite
# -----------------------------------------------------------------------------
testsuite unit_tests:
    setup:
        python:
            # Code to run before the test suite starts (e.g. mock setup)
            pass

    testcase test_variable_assignment:
        $ test_gold = 100
        $ test_gold += 50
        assert eval("test_gold == 150")
        $ pause 0.01  # Resets internal statement timer in pure python test cases

    testcase test_structural_object_inheritance:
        python:
            # Verify custom game models subclass renpy.store.object for rollback tracking
            assert issubclass(renpy.store.object, object)
            sys.stdout.flush()
        $ pause 0.01

# -----------------------------------------------------------------------------
# 2. Rollback Verification Testsuite (Behavioral Simulation)
# -----------------------------------------------------------------------------
init python:
    class ExampleRollbackSentinel(NoRollback):
        def __init__(self):
            self.phase = "init"

default example_sentinel = ExampleRollbackSentinel()
default example_score = 10

label example_rollback_test_label:
    if example_sentinel.phase == "init":
        $ example_score = 50
        $ renpy.checkpoint()
        $ example_score = 100
        $ example_sentinel.phase = "mutated"
        $ renpy.rollback()
    elif example_sentinel.phase == "mutated":
        $ assert example_score == 50, "Rollback failed: score did not revert to checkpoint state"
        $ example_sentinel.phase = "init"
        $ renpy.return_statement()

testsuite rollback_tests:
    testcase test_rollback_checkpoint:
        $ renpy.call_in_new_context("example_rollback_test_label")
        $ pause 0.01

# -----------------------------------------------------------------------------
# 3. Spatial End-to-End (E2E) UI Testsuite
# -----------------------------------------------------------------------------
# Note: E2E spatial UI suites should be named with '_e2e_ui_tests' so CI can filter them with --exclude-e2e if needed.
screen example_popup_screen():
    modal True
    frame:
        align (0.5, 0.5)
        textbutton "CLOSE ME":
            action Hide("example_popup_screen")

testsuite example_e2e_ui_tests:
    testcase test_e2e_screen_interaction:
        # Step 1: Clear background enter transitions and hide main menu
        $ renpy.transition(None)
        $ renpy.hide_screen("main_menu")

        # Step 2: Show screen & CRITICAL: force focus list rebuild frame 1
        $ renpy.show_screen("example_popup_screen")
        $ renpy.restart_interaction()
        pause 0.2

        # Step 3: Simulate user spatial click matching rendered UI text
        click "CLOSE ME"
        pause 0.2

        # Step 4: Verify screen was closed
        $ assert not renpy.get_screen("example_popup_screen"), "Screen should be hidden after button click"
