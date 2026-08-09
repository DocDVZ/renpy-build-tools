---
name: changelog-maintenance
description: Guidelines and procedure for inspecting branch changes, git logs, and updating CHANGELOG.md with concise, short version release notes in descending order. Use when preparing releases, bumping version strings, or summarizing recent commit history.
---

# Changelog Maintenance Skill

Use this skill when recording version updates, preparing release notes, or maintaining `CHANGELOG.md`.

## Guidelines & Best Practices

### 1. Version Order & Formatting
- **Descending Order:** The latest release entry must always be placed at the top of [CHANGELOG.md](../../CHANGELOG.md) directly below the main document header.
- **Short Concise Messages:** Provide a list of changes in a form of short messages, without broad descriptions or verbose code snippets.
- **Standardized Version Headings:** Format version headers as `## [X.Y.Z] - YYYY-MM-DD`.

### 2. Inspecting Branch Changes
Before writing or updating changelog entries, inspect uncommitted changes and commit history on the active git branch:

1. **Check Working Directory & Staging Area:**
   ```powershell
   git status
   git diff
   ```
2. **Inspect Recent Commit History:**
   ```powershell
   git log -n 10 --oneline
   ```
3. **Inspect Target Files:** Check `VERSION`, `manage.py`, `.renpy-tools/`, `.agents/`, and `tests/` to identify functional changes and structural updates.

### 3. Entry Structure Example
```markdown
## [0.3.1] - 2026-08-09

- Updated system prompt and rules templates with YAML metadata frontmatter and type hint guidelines.
- Fixed lint runner command execution and removed misleading success output.
- Added `renpy-di` skill template for Dependency Injection & EventBus.
- Added `CHANGELOG.md` and `changelog-maintenance` skill.
```

## References
- [Keep a Changelog Format Specification](https://keepachangelog.com/en/1.1.0/)
- [Semantic Versioning Standard](https://semver.org/spec/v2.0.0.html)
