# Ren'Py Build Tools v0.3.1 🚀

[![Version: 0.3.1](https://img.shields.io/badge/version-0.3.1%20%2820260809%29-blue.svg?style=flat-square)](README.md)
[![Changelog](https://img.shields.io/badge/changelog-CHANGELOG.md-orange.svg?style=flat-square)](CHANGELOG.md)
[![Ren'Py 8.5+](https://img.shields.io/badge/Ren'Py-8.5%2B%20%28Python%203%29-ff69b4?style=flat-square)](https://www.renpy.org/)
[![Python 3.12](https://img.shields.io/badge/Python-3.12-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=flat-square)](https://opensource.org/licenses/MIT)

A comprehensive, portable automation toolkit and developer guide for **Ren'Py 8.5+ (Python 3)** visual novel projects. 

This toolkit provides CLI project management, custom static analysis checkers, git pre-push hooks, headless GitHub Actions CI integration, automated unit and E2E screen testing tools, and best-practice architectural patterns for Ren'Py development.

---

## 📋 Table of Contents

- [Features & Detailed Reference](#-features--detailed-reference)
  - [AI Agent Rules & Skills (`.agents/`)](FEATURES.md#-ai-agent-rules--skills-agents)
  - [CLI Runner Reference (`manage.py`)](FEATURES.md#️-cli-runner-reference-managepy)
  - [Asset Encryption & Archiving (`pack` / `unpack`)](FEATURES.md#-asset-encryption--archiving-pack--unpack)
  - [Custom Static Analysis (`static_checks.py`)](FEATURES.md#-custom-static-analysis-renpy-toolsstatic_checkspy)
  - [Git Pre-Push Hook Setup](FEATURES.md#-git-pre-push-hook-setup)
  - [Headless GitHub Actions CI Pipeline](FEATURES.md#️-headless-github-actions-ci-pipeline)
  - [What is an E2E Test?](FEATURES.md#-what-is-an-e2e-test)
  - [Known Nuances & Technical Troubleshooting Guide](FEATURES.md#-known-nuances--technical-troubleshooting-guide)
- [How It Helps You (Even If You're Not a Software Engineer!)](#-how-it-helps-you-even-if-youre-not-a-software-engineer)
- [Quick Start & Automated Installation](#-quick-start--automated-installation)

---

## ✨ Features & Detailed Reference

For comprehensive documentation on system features, CLI commands, static analysis checks, asset encryption, CI workflows, and technical troubleshooting, see **[FEATURES.md](FEATURES.md)**.

- **[🛠️ CLI Runner Reference (`manage.py`)](FEATURES.md#️-cli-runner-reference-managepy)**: Unified cross-platform thin CLI launcher for running, linting, testing, warping, bumping, and cleaning compiled project files.
- **[🔐 Asset Encryption & Archiving (`pack` / `unpack`)](FEATURES.md#-asset-encryption--archiving-pack--unpack)**: Secure per-folder encrypted archiving (AES-256 / PBKDF2-HMAC-SHA256) with differential backup and size safety guards for sensitive media assets.
- **[⚙️ Automated Installation & Updates (`quickstart` / `update`)](FEATURES.md#️-cli-runner-reference-managepy)**: Single-command quickstart setup for target Ren'Py projects and automated updates to keep build tools current.
- **[🔍 Custom Static Analysis Checks (`static_checks.py`)](FEATURES.md#-custom-static-analysis-renpy-toolsstatic_checkspy)**: Validation engine checking asset path casing for Steam Deck / Linux compatibility, save/rollback variable state safety, and script flow integrity.
- **[🤖 AI Agent Integration (`.agents/`)](FEATURES.md#-ai-agent-rules--skills-agents)**: Pre-configured rules and workspace skills template for AI Coding Assistants (e.g., Antigravity, Cursor, Windsurf, Copilot) enforcing project architecture, asset conventions, save/rollback safety, and testing standards automatically.
- **[⚓ Git Push Hook Setup](FEATURES.md#-git-pre-push-hook-setup)**: Prevents broken code, missing assets, or failing unit tests from reaching your remote repository.
- **[☁️ Headless CI Pipeline (GitHub Actions)](FEATURES.md#️-headless-github-actions-ci-pipeline)**: Caches Ren'Py SDKs, sets up virtual 1080p display buffers (`Xvfb`), configures software OpenGL rendering (`Mesa DRI`), and publishes automated build summaries.
- **[🧪 Comprehensive Testing Framework (`renpy.test`)](FEATURES.md#-what-is-an-e2e-test)**: Patterns for unit logic tests, `pickle` serialization checks, rollback state simulation, and spatial E2E screen UI testing (`--exclude-e2e` support).
- **[⚡ Technical Troubleshooting & Nuances Guide](FEATURES.md#-known-nuances--technical-troubleshooting-guide)**: Solutions for headless GL rendering, resolution clipping, focus lists, and UTF-8 BOM log parsing.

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



## 📝 License

This build system toolkit is open-source and released under the MIT License. Feel free to incorporate it into any commercial or non-commercial Ren'Py project!
