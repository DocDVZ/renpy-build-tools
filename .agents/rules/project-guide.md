# project-guide.md

---
description: Guidelines and rules for developing the Ren'Py Build Tools repository.
---

# Ren'Py Build Tools Developer Guide

## Project Overview & Description
This repository (**Ren'Py Build Tools**) provides a portable automation toolkit, CLI management system, static analysis engines, git hooks, headless CI workflows, and automated testing frameworks for **Ren'Py 8.5+ (Python 3)** visual novel projects.

Key components of this repository:
- **CLI Runner (`manage.py`)**: Thin generic launcher resolving version and proxying commands to `.renpy-tools/proxy.py`.
- **Static Analysis Engine (`.renpy-tools/static_checks.py`)**: Custom checkers for asset casing, save/rollback variable state, call stack flow, label indentation, init declarations, and transform/style variable references.
- **Quickstart & Updater (`.renpy-tools/quickstart.py`, `.renpy-tools/updater.py`)**: Automated project installer and version updater engine.
- **Tool Suite Unit Tests (`tests/`)**: Python unit tests (`test_static_checks.py`, `test_quickstart_and_update.py`) for verifying build tool functionality.
- **Git Hook Setup (`.githooks/pre-push`)**: Automated pre-push validation script executing tool unit tests.
- **CI Workflows (`.github/workflows/ci.yml`)**: Headless display (Xvfb) & Mesa DRI software rendering runner configurations.
- **Shareable Component Templates (`.renpy-tools/templates/`)**: Consolidated starter rules, skills, CI workflows, and git hooks templates deployed to target projects during `quickstart` and `update`.

---

## Core Guidelines & Workflow

### 1. Coding Standards & Reference Guidance
- Write clean, modern **Python 3.12+** code with type hints across all Python files (`manage.py`, `.renpy-tools/*.py`, test scripts).
- Keep code cross-platform compatible (Windows, Linux, macOS). Always use `os.path` or `pathlib` for file operations and parse UTF-8 log files with BOM handling (`encoding="utf-8-sig"` where necessary).
- **File Header Requirement**: Start every file with a leading filename comment (e.g., `# manage.py` or `# static_checks.py`) to prevent context loss during automated edits.
- **Ren'Py Reference Guidance (`.renpy-tools/templates/.agents.example/`)**: Check `.renpy-tools/templates/.agents.example/` for Ren'Py-specific workspace skills and guidance (`renpy-scripting`, `renpy-assets`, `renpy-development`, `renpy-testing`). It contains recommendations on Ren'Py code style, testing patterns, and known engine issues/nuances.

### 2. Testing & Verification Workflow
- **Main Toolset Unit Test Suite**: The primary test suite for this toolset is Python `unittest` executing tests inside the `tests/` directory:
  ```bash
  python -m unittest discover tests
  ```
  Run this command to verify tool engine logic whenever modifying `manage.py`, `static_checks.py`, or test utilities.
- **Target Project Verification**: `python manage.py` commands (`python manage.py check`, `python manage.py lint`, `python manage.py test`) run the build tools against a target Ren'Py project (configured in `.env` via `RENPY_GAME_DIR`). Trigger these commands to verify how the tools work on an actual project setup.

### 3. Documentation & README Maintenance Requirement
- **ALWAYS update README.md** whenever introducing functional changes, new CLI flags or commands, new static checks, or modified workflow procedures.
- Ensure all usage tables, directory structure trees, and technical troubleshooting guides reflect current codebase behavior.

### 4. Version Bumping Requirement
- **ALWAYS ask the user about version bumping** when introducing functional changes, new features, or structural refactoring.
- If approved, update the version string in `VERSION` and the version badge link/label in `README.md`.