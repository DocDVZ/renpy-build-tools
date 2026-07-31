# 📚 Features & Detailed Reference Guide

This document provides detailed descriptions of the features, CLI commands, static analysis checkers, asset encryption, CI pipelines, and technical troubleshooting for **Ren'Py Build Tools**.

For installation and quickstart instructions, see [README.md](README.md).

---

## 📋 Table of Contents

- [🤖 AI Agent Rules & Skills (`.agents/`)](#-ai-agent-rules--skills-agents)
- [🛠️ CLI Runner Reference (`manage.py`)](#️-cli-runner-reference-managepy)
- [🔐 Asset Encryption & Archiving (`pack` / `unpack`)](#-asset-encryption--archiving-pack--unpack)
- [🔍 Custom Static Analysis (`.renpy-tools/static_checks.py`)](#-custom-static-analysis-renpy-toolsstatic_checkspy)
- [⚓ Git Pre-Push Hook Setup](#-git-pre-push-hook-setup)
- [☁️ Headless GitHub Actions CI Pipeline](#-headless-github-actions-ci-pipeline)
- [🧪 What is an E2E Test?](#-what-is-an-e2e-test)
- [⚡ Known Nuances & Technical Troubleshooting Guide](#-known-nuances--technical-troubleshooting-guide)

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
| `python manage.py pack <src> <dst> \| <alias>` | Packs folder tree into encrypted (`.zip.enc`) or zip per-folder node archives. |
| `python manage.py unpack <src> <dst> \| <alias>` | Unpacks archives, restoring folder tree and creating `rpt-bkp-<timestamp>` backups for differing existing files. |
| `python manage.py setup [--skip-hooks]` | Registers `.githooks/` in Git configuration (`core.hooksPath`) and runs environment verification. |
| `python manage.py verify` | Verifies project paths, `.env` file, and Ren'Py SDK binaries. |

### Environment Parameters (`.env` or OS Environment)
`manage.py` reads options from a local `.env` file or system environment variables:
- `RENPY_SDK`: Path to your local Ren'Py SDK root folder (e.g., `C:\renpy\renpy-8.5.3-sdk`).
- `RENPY_GAME_DIR`: Configurable path to your game source folder relative to project root (Default: `game`).
- `RENPY_TESTS_DIR`: Configurable path to your game's automated tests directory relative to project root (Default: `game/scripts/tests`).
- `RENPY_TEST_TIMEOUT`: Default execution safety timeout in seconds for test suites (Default: `30.0`).
- `RPT_ENCRYPTION_KEY`: Secret passphrase used to encrypt/decrypt `.zip.enc` asset archives.
- `RPT_PACK_WARN_MB`: Uncompressed content size warning threshold in MB per archive node (Default: `500.0`).
- `RPT_PACK_LIMIT_MB`: Hard content size limit threshold in MB per archive node (Default: `1000.0`).
- `RPT_OBFUSCATE_PATHS`: Enables SHA-256 path hashing for output archive folders/files (Default: `false`).
- `alias.<name>` / `RPT_ALIAS_<name>`: Custom path alias definitions for single-argument execution (e.g. `alias.assets_pack=game/images/assets game/images/assets-archive`).

### Test Runner Flags:
- `-s, --silent`: Suppresses output for passing test cases, printing only failure tracebacks and final summary statistics (ideal for clean CI logs and fast local verification).
- `--exclude-e2e`: Runs all unit test suites while skipping spatial E2E screen UI suites (uses name matching).
- `--timeout <seconds>`: Sets the maximum execution timeout before auto-terminating (default: 30s).
- `--no-kill`: Keeps the Ren'Py engine alive after test completion for visual inspection.

> ℹ️ **Note on `--exclude-e2e` Name Matching**: The `--exclude-e2e` flag automatically scans defined `testsuite` blocks inside `game/scripts/tests/` and excludes any suite whose name contains the substring `"e2e"` (case-insensitive name matching, e.g. `combat_e2e_ui_tests`). This allows CI pipelines to execute fast logic unit tests while skipping slower spatial screen interaction tests if desired.

---

## 🔐 Asset Encryption & Archiving (`pack` / `unpack`)

> 💡 **Repository ToS Recommendation**: We strongly advise respecting host platform Terms of Service. If your project contains adult (NSFW) or restricted assets, consider hosting your code on repositories with dedicated NSFW-friendly policies (such as [GitGud.io](https://gitgud.io/)). However, we recognize there are many valid reasons to require content privacy alongside version control (e.g. preventing automated media scanning flags, protecting unreleased assets, or maintaining team privacy).

Ren'Py projects often contain sensitive media assets (such as adult artwork, confidential story graphics, or licensed audio) that could trigger automated content scanners when committed in plaintext. The `pack` and `unpack` commands provide **per-folder node encryption** using 100% Python standard library tools (zero external `pip` dependencies).

### Features
- **Per-Folder Archiving**: Archives each directory node containing files independently (`<foldername>.zip.enc`), mirroring the source folder structure. Modifying one file only updates its specific archive in Git LFS rather than forcing a multi-gigabyte re-upload.
- **Zero-Dependency Encryption**: Uses PBKDF2-HMAC-SHA256 key derivation with authenticated keystream encryption (Encrypt-then-MAC). If `RPT_ENCRYPTION_KEY` is omitted, packs as standard unencrypted `.zip` archives.
- **Differential Backup**: When unpacking over an existing directory, compares file contents using SHA-256. If an existing file differs, it creates a timestamped backup directory (`rpt-bkp-YYYYMMDD_HHMMSS/`) before replacing the file.
- **Path Aliases**: Define shortcuts in `.env` to avoid typing long paths.
- **Size Safety Limits**: Guards against massive accidental archives (configurable via `RPT_PACK_WARN_MB` and `RPT_PACK_LIMIT_MB`).

### Example Usage

#### 1. Direct Folder Parameters:
```bash
# Pack working folder into encrypted archives
python manage.py pack game/images/nsfw game/images/nsfw-archive

# Unpack archives back to working folder
python manage.py unpack game/images/nsfw-archive game/images/nsfw
```

#### 2. Using Configured Aliases (`.env`):
Define in `.env`:
```env
RPT_ENCRYPTION_KEY=my_super_secret_passphrase_123
alias.nsfw_pack=game/images/nsfw game/images/nsfw-archive
```

Run CLI command using alias:
```bash
# Executes pack for source and target configured in alias.nsfw_pack
python manage.py pack nsfw_pack

# Unpacks using alias
python manage.py unpack nsfw_pack
```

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

---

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
