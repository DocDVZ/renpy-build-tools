# Ren'Py Build Tools v0.2.1 🚀

[![Version: 0.2.1](https://img.shields.io/badge/version-0.2.1%20%2820260730%29-blue.svg?style=flat-square)](README.md)
[![Ren'Py 8.5+](https://img.shields.io/badge/Ren'Py-8.5%2B%20%28Python%203%29-ff69b4?style=flat-square)](https://www.renpy.org/)
[![Python 3.12](https://img.shields.io/badge/Python-3.12-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=flat-square)](https://opensource.org/licenses/MIT)

A comprehensive, portable automation toolkit and developer guide for **Ren'Py 8.5+ (Python 3)** visual novel projects. 

This toolkit provides CLI project management, custom static analysis checkers, git pre-push hooks, headless GitHub Actions CI integration, automated unit and E2E screen testing tools, and best-practice architectural patterns for Ren'Py development.

---

## 📋 Table of Contents

- [Features](#-features)
- [How It Helps You (Even If You're Not a Software Engineer!)](#-how-it-helps-you-even-if-youre-not-a-software-engineer)
- [Quick Start & Automated Installation](#-quick-start--automated-installation)
- [AI Agent Rules & Skills (`.agents`)](#-ai-agent-rules--skills-agents)
- [CLI Runner Reference (`manage.py`)](#-cli-runner-reference-managepy)
- [Custom Static Analysis (`static_checks.py`)](#-custom-static-analysis-static_checkspy)
- [Git Pre-Push Hook Setup](#-git-pre-push-hook-setup)
- [Headless GitHub Actions CI Pipeline](#-headless-github-actions-ci-pipeline)
- [What is an E2E Test?](#-what-is-an-e2e-test)
- [Known Nuances & Technical Troubleshooting Guide](#-known-nuances--technical-troubleshooting-guide)

---

## ✨ Features

- **CLI Management Runner (`manage.py`)**: Unified cross-platform thin CLI launcher for running, linting, testing, warping, and cleaning compiled project files.
- **Automated Installation & Updates (`quickstart` / `update`)**: Single-command quickstart setup for target Ren'Py projects and automated updates to keep build tools current.
- **Custom Static Analysis Checks**: Validation engine checking asset path casing for Steam Deck / Linux compatibility, save/rollback variable state safety, and script flow integrity.
- **AI Agent Integration (`.agents`)**: Pre-configured rules and workspace skills template for AI Coding Assistants (e.g., Antigravity, Cursor, Windsurf, Copilot) enforcing project architecture, asset conventions, save/rollback safety, and testing standards automatically.
- **Git Push Hook Integration**: Prevents broken code, missing assets, or failing unit tests from reaching your remote repository.
- **Headless CI Pipeline (GitHub Actions)**: Caches Ren'Py SDKs, sets up virtual 1080p display buffers (`Xvfb`), configures software OpenGL rendering (`Mesa DRI`), and publishes automated build summaries.
- **Comprehensive Testing Framework**: Patterns for unit logic tests, `pickle` serialization checks, rollback state simulation, and spatial E2E screen UI testing (`renpy.test`).

---

## 💡 How It Helps You (Even If You're Not a Software Engineer!)

Creating a visual novel is an incredible artistic journey of writing, illustration, and music. However, as your project grows to hundreds of dialogue lines, dynamic character stats, multiple narrative branches, and custom UI screens, subtle bugs inevitably sneak in. 

Without automated tools, finding those bugs usually means manually replaying your game over and over—or worse, receiving crash reports from players after you launch on Steam or Itch.io.

Here is how this toolkit protects your game and saves you dozens of hours:

1. **No More Linux & Steam Deck Launch Crashes**:
   Windows ignores capital letters in file paths (`BG_Castle.png` and `bg_castle.png` work identically). But Linux and Steam Deck do **NOT**! A single mismatched capital letter in an image or sound path will instantly crash your game on Steam Deck. `python manage.py check` catches these casing mismatches on your Windows machine before you ever release a build.

2. **Save Game & Rollback Protection**:
   Ren'Py has an amazing feature that lets players roll back dialogue and save their progress. However, if you declare game state variables inside standard Python code blocks (`init python:`), Ren'Py will silently ignore them during saves and rollbacks. Players loading a save file mid-game will find their stats reset or corrupted. Our static check alerts you immediately so every variable is safely registered.

3. **Automated Tests You Write Save You Hours of Replaying**:
   When you write test scripts for your key gameplay features (like a mini-game, stat calculator, or quest system), you never have to manually click through 40 minutes of dialogue just to check if a code change in Chapter 1 broke Chapter 4. Running `python manage.py test` executes all your written test cases in seconds.

4. **Catch Errors Before Pushing Code**:
   The built-in git pre-push hook acts as a friendly spell-checker. It checks for typos, Ren'Py syntax errors, missing asset files, and broken tests before you push code to GitHub or share it with your team.

5. **Set It and Forget It with CI (Continuous Integration)**:
   Every time you push code to GitHub, GitHub Actions spins up a virtual computer in the cloud to build and test your game automatically. If anything breaks, you get an immediate alert explaining exactly what failed.

---

## 📦 Quick Start & Automated Installation

`renpy-build-tools` supports two flexible integration workflows: **Direct Project Integration** (installing build tools into your game project root) or **Standalone Usage** (running build tools from a central folder without copying any files into your game repository).

---

### ⚙️ Prerequisites

- **Ren'Py Compatibility**: Designed around **Ren'Py 8.5+** (Python 3 environment), though it will likely work with **Ren'Py 8.0+** as well.
- **Python Environment**: If you have Ren'Py installed, you already have Python bundled with it.
  
  Verify if Python is accessible from your system command line:
  ```bash
  python --version
  ```

#### Configuring Path to Ren'Py Bundled Python

If `python` is not added to your system `PATH` environment variable, you do not need to install Python separately. You can run CLI commands directly using the Python executable bundled inside your Ren'Py SDK installation folder:

- **Windows (PowerShell / Command Prompt)**:
  ```powershell
  # Direct invocation using Ren'Py bundled Python:
  C:\path\to\renpy-8.5.3-sdk\lib\py3-windows-x86_64\python.exe manage.py quickstart path/to/your-renpy-project
  ```
  *Alias setup (PowerShell / CMD)*:
  ```powershell
  # PowerShell alias (current session or profile):
  Set-Alias -Name python -Value "C:\path\to\renpy-8.5.3-sdk\lib\py3-windows-x86_64\python.exe"

  # Command Prompt (cmd.exe) macro:
  doskey python="C:\path\to\renpy-8.5.3-sdk\lib\py3-windows-x86_64\python.exe" $*
  ```

- **Linux**:
  ```bash
  # Direct invocation using Ren'Py bundled Python:
  /path/to/renpy-8.5.3-sdk/lib/py3-linux-x86_64/python manage.py quickstart path/to/your-renpy-project
  ```
  *Alias setup (bash / zsh)*:
  ```bash
  # Add alias to ~/.bashrc or ~/.zshrc:
  alias python="/path/to/renpy-8.5.3-sdk/lib/py3-linux-x86_64/python"
  ```

- **macOS**:
  ```bash
  # Direct invocation using Ren'Py bundled Python (py3-mac-universal):
  /path/to/renpy-8.5.3-sdk/lib/py3-mac-universal/python manage.py quickstart path/to/your-renpy-project
  ```
  *Alias setup (zsh / bash)*:
  ```bash
  # Add alias to ~/.zshrc or ~/.bash_profile:
  alias python="/path/to/renpy-8.5.3-sdk/lib/py3-mac-universal/python"
  ```

---

### Workflow 1: Direct Project Integration (Recommended)

Equips your game repository directly with build tools, Git hooks, AI agent rules, and CI workflows:

1. **Run quickstart**:
   ```bash
   python manage.py quickstart path/to/your-renpy-project
   ```
   *If path is omitted, `quickstart` will prompt you interactively.*

2. **Automated Steps performed by Quickstart**:
   - Verifies the target path is a valid Ren'Py project (checks `game/` folder & `.rpy` scripts).
   - Installs the ultra-thin `manage.py` launcher in your project root.
   - Installs tool binaries & templates into `.renpy-tools/rtools-<version>/`.
   - Generates `.renpy-tools/CURRENT_VERSION`.
   - Optionally deploys AI Agent guidelines (`.agents`), CI workflows (`.github`), and Git pre-push hooks (`.githooks`).
   - Auto-detects your Ren'Py SDK location and configures `.env`.
   - Automatically executes `python manage.py setup`.

*Pass `-a` / `--all` to accept all component installations automatically:*
```bash
python manage.py quickstart path/to/your-renpy-project --all
```

---

### Workflow 2: Standalone Usage Mode (Centralized Management)

If you prefer **NOT** to add tool files to your Ren'Py game repository, you can manage and inspect external game projects directly from a central `renpy-build-tools` installation:

1. **Run quickstart in standalone mode**:
   ```bash
   python manage.py quickstart path/to/your-renpy-project --standalone
   ```
   *(Or pass `-s` / select Option 2 interactively).*

2. **Run CLI commands from the central tool directory**:
   ```bash
   python manage.py verify
   python manage.py check
   python manage.py lint
   ```
   *`renpy-build-tools` will target the external Ren'Py project configured in `.env` (`RENPY_GAME_DIR=path/to/your-renpy-project/game`) without modifying any files inside your game repository.*

---

### Automated Updates (`update` & `version`)

Check your current version or update your installed build tools at any time:

```bash
# Check installed tool version
python manage.py version

# Check remote repository and update to latest release
python manage.py update
```

---

### Project Structure (Post-Installation)

```
YourRenpyProject/
├── manage.py                          <- Ultra-thin generic launcher
├── .renpy-tools/
│   ├── CURRENT_VERSION                <- Tracks active tool version
│   └── rtools-0.1/                    <- Versioned core engine & templates
│       ├── proxy.py
│       ├── static_checks.py
│       └── templates/                 <- .agents.example, .github.example, .githooks.example
├── .env                               <- Local SDK paths & configuration
├── .agents/                           <- AI agent guidelines & skills
├── .github/                           <- Headless GitHub Actions CI workflow
└── .githooks/                         <- Git pre-push hook (runs check, lint, test)
```

---

## 🤖 AI Agent Rules & Skills (`.agents/`)

This repository comes pre-equipped with an agentic configuration template system designed for modern AI Coding Assistants (e.g., Antigravity, Cursor, Windsurf, GitHub Copilot).

During `quickstart`, `.agents/` is automatically installed into your game project root, allowing AI assistants to discover project guidelines and specialized domain skills:

### 1. Project-Wide Rules (`.renpy-tools/templates/.agents.example/rules/project-guide.md`)
- **Ren'Py 8.5+ & Python 3 Standards**: Enforces modern Python 3 OOP practices across Ren'Py script and model files.
- **Architectural Separation**: Keeps domain models in Python classes (`game/models/`), views in Ren'Py screens (`game/screens/`), and game controllers in Ren'Py labels.
- **File Header Requirement**: Mandates file headers (e.g. `# hub_scene.rpy` or `# player_service.py`) on all source files to preserve context during automated AI refactoring and prevent line loss in certain editor extensions (e.g., extensions like "Continue" have a bug that consistently loses the first line during edits; adding a top comment is a simple safe buffer that can be removed if not needed).
- **Strict Verification Workflow**: Requires automated verification (`manage.py check`, `manage.py lint`, `manage.py test global -s`) before completing tasks.

### 2. Specialized Workspace Skills (`.renpy-tools/templates/.agents.example/skills/`)
AI assistants read these instruction packages to follow best practices during code generation:
- **`renpy-scripting`**: Syntax standards, Python 3 integration, dialogue structures, choice menus, and screen language patterns.
- **`renpy-assets`**: Visual asset resolution guidelines (16:9 native, 4K supersampling via Ren'Py transforms), audio formats (`.opus`/`.ogg`), and case-sensitive path naming rules.
- **`renpy-development`**: Debugging procedures, save/load/rollback state entity design (`renpy.store.object`), and CLI management operations.
- **`renpy-testing`**: Design patterns for unit logic tests, spatial E2E screen UI testing, and headless CI execution.

---

## 🛠️ CLI Runner Reference (`manage.py`)

`manage.py` orchestrates development tasks using your local Ren'Py SDK without requiring environment variable modifications on your host machine.

| Command | Description |
| :--- | :--- |
| `python manage.py quickstart [path]` | Installs build tools, launcher, AI rules, CI, and git hooks into a project (pass `-s` / `--standalone` for standalone mode, `-a` / `--all` for non-interactive). |
| `python manage.py update` | Checks GitHub repository and updates installed build tools to the latest version. |
| `python manage.py version` | Displays the current installed version and active source directory. |
| `python manage.py run` | Launches the game locally. |
| `python manage.py lint` | Executes Ren'Py's built-in static analysis syntax and label checks. |
| `python manage.py check` | Executes custom static analysis checkers (asset integrity, save/rollback, call stack flow, label declarations, styles, transforms). |
| `python manage.py clean [-v]` | Cleans compiled `.rpyc` and `.pyc` files across the project and reports space freed. |
| `python manage.py warp <file:line>` | Launches the engine and warps directly to a script file and line number (e.g. `game/scripts/scenes/hub.rpy:45`). |
| `python manage.py test [suite] [-s]` | Runs automated tests with real-time output streaming or silent mode (`-s`). |
| `python manage.py bump [part]` | Bumps version string in `VERSION`, `README.md`, and `game/script.rpy` (`minor`, `major`, `patch`). |
| `python manage.py setup [--skip-hooks]` | Registers `.githooks/` in Git configuration (`core.hooksPath`) and runs environment verification. |
| `python manage.py verify` | Verifies project paths, `.env` file, and Ren'Py SDK binaries. |

### Environment Parameters (`.env` or OS Environment)
`manage.py` reads options from a local `.env` file or system environment variables:
- `RENPY_SDK`: Path to your local Ren'Py SDK root folder (e.g., `C:\renpy\renpy-8.5.3-sdk`).
- `RENPY_GAME_DIR`: Configurable path to your game source folder relative to project root (Default: `game`).
- `RENPY_TESTS_DIR`: Configurable path to your game's automated tests directory relative to project root (Default: `game/scripts/tests`).
- `RENPY_TEST_TIMEOUT`: Default execution safety timeout in seconds for test suites (Default: `30.0`).

### Test Runner Flags:
- `-s, --silent`: Suppresses output for passing test cases, printing only failure tracebacks and final summary statistics (ideal for clean CI logs and fast local verification).
- `--exclude-e2e`: Runs all unit test suites while skipping spatial E2E screen UI suites (uses name matching).
- `--timeout <seconds>`: Sets the maximum execution timeout before auto-terminating (default: 30s).
- `--no-kill`: Keeps the Ren'Py engine alive after test completion for visual inspection.

> ℹ️ **Note on `--exclude-e2e` Name Matching**: The `--exclude-e2e` flag automatically scans defined `testsuite` blocks inside `game/scripts/tests/` and excludes any suite whose name contains the substring `"e2e"` (case-insensitive name matching, e.g. `combat_e2e_ui_tests`). This allows CI pipelines to execute fast logic unit tests while skipping slower spatial screen interaction tests if desired.

---

## 🔍 Custom Static Analysis (`.renpy-tools/static_checks.py`)

Run static analysis checks at any time with:
```bash
python manage.py check
```

### 1. Asset Integrity & Case-Sensitivity Checker (`asset-check`)
- **Why it matters**: Windows file systems are case-insensitive (`Background.png` opens even if code asks for `background.png`). However, Linux (SteamOS/Steam Deck) and macOS are case-sensitive. Mismatched casing causes instant crashes on user machines.
- **What it checks**: Scans `.rpy` script files for quoted image, audio, and font file paths and validates that matching files exist on disk with **exact case matching**.

### 2. Image Path & Asset Reference Checker (`image-check`)
- **Why it matters**: Invalid or misspelled image paths in `image`, `scene`, `show`, or `gui` assignments cause blank screens or runtime crashes on player machines.
- **What it checks**: Validates all image paths referenced in script sources (image declarations, scene/show statements, gui assignments, string literals with `.png`/`.jpg`/`.webp`/`.gif`) against actual files on disk under `game/` with exact case matching.

### 3. Save & Rollback Bug Detector (`rollback-check`)
- **Why it matters**: Variables declared with Python assignment inside `init python:` blocks are evaluated once at game launch. Ren'Py's rollback and save game systems **ignore** these variables. If a player saves or rolls back, their progress in these variables is lost or corrupted.
- **What it checks**: Scans `init python:` blocks for dynamic state variables assigned with `=` and alerts you to move them to top-level `default` declarations.

### 4. Call Stack Growth & Flow Checker (`flow-check`)
- **Why it matters**: In Ren'Py, `call label_name` pushes execution context onto the call stack expecting a `return`. If a called label jumps or ends without `return` (or if labels call each other in a loop), the call stack grows continuously until reaching Ren'Py's ~200 stack limit and crashing.
- **What it checks**: Detects labels invoked via `call` that lack `return` statements or form recursive call loops without returning, suggesting `jump` instead.

### 5. Label Statement Indentation Checker (`indentation-check`)
- **Why it matters**: All dialogue, choices, and statements inside a Ren'Py label block must be indented. Unindented statements at column 0 inside a label alter block parsing and cause subtle flow bugs.
- **What it checks**: Scans `.rpy` files for unindented statements immediately following label definitions.

### 6. Init Declarations in Labels Checker (`label-decl-check`)
- **Why it matters**: Ren'Py moves init statements (`default`, `define`, `transform`, `style`, `image`, `screen`, `init`) out of labels at startup. Declarations inside labels run ONLY ONCE at game start, NOT when the label executes during gameplay. New developers often assume putting `default x = 1` inside a label will reset `x` during play.
- **What it checks**: Flags any init-time declaration placed inside label blocks, recommending dynamic python assignments (`$ var = val`) for runtime state changes instead.

### 7. Defaulted Variables in Style Definitions Checker (`style-var-check`)
- **Why it matters**: Ren'Py `style` definitions are parsed only once at init time. Using a `default` variable inside a style definition evaluates the variable's initial value once at game startup; future dynamic changes to the defaulted variable during gameplay will NOT update the style.
- **What it checks**: Scans `style` blocks and property assignments for references to `default` variables.

### 8. Defaulted/Global Variables in Transform Definitions Checker (`transform-var-check`)
- **Why it matters**: `transform` blocks freeze non-parameter global and defaulted variable values at init time. Dynamic runtime variable changes will not affect the transform unless the variable is explicitly passed into the transform signature as a parameter.
- **What it checks**: Identifies references to defaulted/global variables inside transform definitions that are not declared as explicit transform parameters.

### Inline Ignore Directives (`# noqa`)
To skip static analysis on a specific line, add an inline comment:
- `# noqa` — Ignores all checks on this line.
- `# noqa: asset-check`, `# noqa: image-check`, `# noqa: rollback-check`, `# noqa: flow-check`, `# noqa: indentation-check`, `# noqa: label-decl-check`, `# noqa: style-var-check`, `# noqa: transform-var-check`.

---

## ⚓ Git Pre-Push Hook Setup

The `.githooks/pre-push` script automatically runs `manage.py check`, `manage.py lint`, and `manage.py test global -s` before any code is pushed to your remote repository.

### Activation:
Run:
```bash
python manage.py setup
```
*(This executes `git config core.hooksPath .githooks` under the hood)*

### Bypassing in Emergencies:
```bash
git push --no-verify
```

---

## ☁️ Headless GitHub Actions CI Pipeline

### CI Template for Game Repositories (`.github.example/workflows/ci.yml`)
The starter workflow template is provided in `.github.example/workflows/ci.yml`. To activate automated CI in your game repository, copy `.github.example/workflows/ci.yml` to `.github/workflows/ci.yml` in your game project root.

> 💡 **Template vs Active CI**: 
> - **`.github.example/workflows/ci.yml`**: Example configuration template to copy into individual Ren'Py game projects.
> - **`.github/workflows/ci.yml`**: Active CI workflow running automated checks and tool unit tests directly for this build tools repository.

### Features of the CI Pipeline:
- **Automatic SDK Caching**: Downloads and caches the Ren'Py SDK archive to speed up workflow runtimes.
- **Headless Display & Graphic Emulation**: Configures `Xvfb` (virtual frame buffer), Mesa DRI software rendering (`LIBGL_ALWAYS_SOFTWARE=1`), and dummy audio drivers (`SDL_AUDIODRIVER=dummy`, `RENPY_SOUND=dummy`) for headless Linux containers.
- **Workflow Steps**:
  1. `manage.py verify`
  2. `manage.py check`
  3. `manage.py lint` (in virtual 1080p display)
  4. `manage.py test global -s` (in virtual 1080p display with silent passing tests)
- **Log Uploads on Failure**: Automatically attaches `log.txt`, `traceback.txt`, and `errors.txt` as GitHub build artifacts when a failure occurs.

## 🧪 What is an E2E Test?

Starting with **Ren'Py 8.5+**, Ren'Py introduced a native **Automated Testing Framework** (`renpy.test` engine) capable of performing End-to-End (E2E) UI testing. 

An **E2E (End-to-End) test** simulates real player interactions directly against rendered screens—imitating mouse clicks on buttons, navigating menus, executing screen actions, and pausing for transitions—without requiring manual playtesting.

### Example E2E Test Structure
You can define E2E test suites inside `.rpy` files (see `examples/test_example.rpy` for a full template):

```renpy
# Define an E2E testsuite
testsuite menu_e2e_ui_tests:
    testcase test_open_and_close_popup:
        # 1. Clear background enter transitions and hide main menu
        $ renpy.transition(None)
        $ renpy.hide_screen("main_menu")

        # 2. Mount screen & force focus list rebuild frame 1
        $ renpy.show_screen("example_popup_screen")
        $ renpy.restart_interaction()
        pause 0.2

        # 3. Simulate user click matching visible screen text
        click "CLOSE ME"
        pause 0.2

        # 4. Verify game state / screen visibility
        $ assert not renpy.get_screen("example_popup_screen"), "Screen should be hidden after click"
```

### ⚠️ Feature Quirks & Skipping E2E Tests (`--exclude-e2e`)
Because this automated test suite system is a relatively new feature in Ren'Py 8.5+, it is **not yet fully polished**. When running E2E tests in automated runners or headless CI environments, developers may encounter technical quirks such as screen focus list rebuild requirements, Xvfb resolution clipping, or statement timer accumulation (see [Known Nuances & Technical Troubleshooting Guide](#-known-nuances--technical-troubleshooting-guide) below for detailed explanations and solutions).

Because of these potential quirks, `manage.py test` includes an explicit `--exclude-e2e` flag:

```bash
python manage.py test --exclude-e2e
```

This flag allows developers and CI pipelines to selectively skip spatial E2E screen tests while continuing to run fast unit logic tests—without needing to rearrange or move your test files. 

*(As long as developers follow the naming convention of including `"e2e"` in spatial test suite names, e.g. `combat_e2e_ui_tests` or `menu_e2e_ui_tests`, `manage.py test --exclude-e2e` will filter them out automatically via name matching).*

---

## ⚡ Known Nuances & Technical Troubleshooting Guide

### 1. Headless CI Xvfb 1080p Resolution Requirement
- **Problem**: Standard `xvfb-run` defaults to an 800x600 virtual screen. If your game runs at 1920x1080, buttons rendered outside 800x600 (e.g. `pos (500, 900)`) are clipped off-screen. `click "Text"` statements will fail with `RenpyTestTimeoutError`.
- **Solution**: Always specify explicit 1080p server args in CI workflows:
  `xvfb-run --auto-servernum --server-args="-screen 0 1920x1080x24 +extension GLX +render -noreset" python manage.py test global`

### 2. Mesa DRI Software GL & Dummy Audio Drivers
- **Problem**: Headless Linux CI runners lack physical GPUs and sound cards. Ren'Py engine startup can crash or freeze during audio/GL initialization.
- **Solution**: Set environment flags in your CI runner:
  `LIBGL_ALWAYS_SOFTWARE=1`, `SDL_AUDIODRIVER=dummy`, `RENPY_SOUND=dummy`.

### 3. Accumulated Statement Timeouts in Pure Python Tests
- **Problem**: Running many pure Python `testcase` statements sequentially without frame updates can cause Ren'Py's internal test node timer (`last_state_change`) to accumulate time across testcases and hit the safety timeout.
- **Solution**: Add `$ pause 0.01` at the end of pure Python `testcase` definitions to force a frame tick and reset `last_state_change` back to 0.

### 4. Rebuilding Screen Focus Lists (`$ renpy.restart_interaction()`)
- **Problem**: `$ renpy.show_screen()` queues screen display states, but Ren'Py's focus list remains populated with old screen targets until an interaction cycle occurs. `click "Text"` may target old hitboxes.
- **Solution**: Always call `$ renpy.restart_interaction()` immediately after `$ renpy.show_screen(...)` in test cases.

### 5. Output Stream Buffering in Subprocesses
- **Problem**: Standard `print()` statements in Python blocks inside test cases are block-buffered when stdout is piped into runner scripts or Xvfb. Real-time test logs won't appear until process exit.
- **Solution**: Use `print(..., flush=True)` or call `import sys; sys.stdout.flush()` inside testcase Python blocks.

### 6. UTF-8 BOM Diagnostic Logs
- **Problem**: Ren'Py writes diagnostic logs (`errors.txt`, `traceback.txt`) with UTF-8 BOM (`\ufeff`) byte order markers, causing decoding errors in standard tools.
- **Solution**: Parse diagnostic log files using `encoding="utf-8-sig"`.

### 7. Orphan Compiled Files (`.rpyc` / `.pyc`)
- **Problem**: Renaming or moving `.rpy` script files leaves behind old compiled `.rpyc` files. Ren'Py will continue loading orphan `.rpyc` files during initialization, silently executing old code.
- **Solution**: Run `python manage.py clean` to recursively purge all compiled `.rpyc` files.

---

## 📝 License

This build system toolkit is open-source and released under the MIT License. Feel free to incorporate it into any commercial or non-commercial Ren'Py project!
