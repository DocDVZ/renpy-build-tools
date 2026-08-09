# Changelog

All notable changes to the **Ren'Py Build Tools** project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.3.1] - 2026-08-09

- Updated system prompt and rules templates with YAML metadata frontmatter, strict type hint guidelines, and wildcard import thresholds.
- Added 9-slice frame scaling guidance (`Frame` pre-scaling) to asset management skills.
- Added pure Python service architecture (`services.rpy`) and dynamic init wrapper guidance to development skills.
- Added `renpy-di` Dependency Injection & EventBus skill template (`@service`, `@repository`, `@component`, `@post_construct`, `@event_listener`).
- Fixed Ren'Py lint runner command execution and removed misleading success message output.
- Added `CHANGELOG.md` and `changelog-maintenance` agent skill for automated release tracking.

## [0.3.0] - 2026-07-31

- Added asset packing and unpacking CLI commands (`python manage.py pack` / `unpack`) with AES encryption.
- Added `.renpy-tools/proxy.py` asset encryption runner.

## [0.2.0] - 2026-07-30

- Added Quickstart (`python manage.py quickstart`) and Update (`python manage.py update`) automation engines.
- Added Standalone Mode configuration for working against external Ren'Py project directories.
- Added Python `unittest` suite (`tests/`) verifying tool engine logic.

## [0.1.0] - 2026-07-27

- Initial release of Ren'Py Build Tools CLI runner (`manage.py`).
- Added custom static analysis engines (`static_checks.py`) for asset casing and rollback state checks.
- Added Git pre-push hooks (`.githooks/pre-push`) and GitHub Actions CI workflow (`.github/workflows/ci.yml`).
