# static_checks.py
"""
Ren'Py Static Analysis Checkers:
1. Asset Integrity & Case-Sensitivity Checker
2. Save & Rollback Bug Detector
"""

import os
import re
import sys
from dataclasses import dataclass
from typing import List, Dict, Set, Optional, Tuple


@dataclass
class CheckIssue:
    file: str
    line: int
    checker: str  # "asset-check" or "rollback-check"
    issue_type: str
    message: str
    suggestion: str
    code_snippet: str = ""


# Common file extensions for assets in Ren'Py projects
ASSET_EXTENSIONS = {
    ".png", ".jpg", ".jpeg", ".webp", ".gif",
    ".ogg", ".mp3", ".wav", ".opus", ".flac",
    ".ttf", ".otf",
    ".webm", ".ogv", ".mp4"
}

# Built-in assets provided directly by the Ren'Py SDK runtime container
RENPY_BUILTIN_ASSETS = {
    "dejavusans.ttf",
    "dejavusans-bold.ttf",
    "dejavusans-oblique.ttf",
}

# Regex to find quoted string literals
STRING_LITERAL_REGEX = re.compile(r'["\']([^"\']+)["\']')

# Keywords/prefixes that indicate safe configuration/library assignments in init python
SAFE_ASSIGNMENT_PREFIXES = (
    "config.", "gui.", "style.", "persistent.", "renpy.", "store.", "_", "bubble."
)


def _should_ignore(line_content: str, checker_name: str) -> bool:
    """Checks if a script line contains an inline noqa ignore directive."""
    if "#" not in line_content:
        return False
    comment = line_content.split("#", 1)[1].lower().strip()
    if "noqa" in comment:
        if "noqa" == comment or "noqa:" not in comment:
            return True
        if checker_name in comment:
            return True
    if f"{checker_name}: ignore" in comment or f"{checker_name}:ignore" in comment:
        return True
    return False


def check_asset_integrity(project_dir: str) -> List[CheckIssue]:
    """
    Scans .rpy script files for image/audio references and verifies that
    referenced files exist on disk with exact case-sensitive matching.
    """
    issues: List[CheckIssue] = []
    game_dir = os.path.join(project_dir, "game")
    if not os.path.exists(game_dir):
        return issues

    # 1. Index all actual filesystem assets under game/
    exact_files: Set[str] = set()
    lower_files: Dict[str, str] = {}

    for root, _, files in os.walk(game_dir):
        for file in files:
            full_path = os.path.join(root, file)
            rel_path = os.path.relpath(full_path, game_dir).replace("\\", "/")
            exact_files.add(rel_path)
            lower_files[rel_path.lower()] = rel_path

    # 2. Traverse .rpy files and check asset references
    for root, _, files in os.walk(game_dir):
        for file in files:
            if not file.endswith(".rpy") or file.endswith(".rpyc"):
                continue

            file_path = os.path.join(root, file)
            rel_script_path = os.path.relpath(file_path, project_dir).replace("\\", "/")

            try:
                with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                    lines = f.readlines()
            except OSError:
                continue

            for line_idx, line in enumerate(lines, start=1):
                if _should_ignore(line, "asset-check"):
                    continue

                code_part = line.split("#", 1)[0] if "#" in line else line
                matches = STRING_LITERAL_REGEX.findall(code_part)

                for ref in matches:
                    ref_str = ref.strip()
                    if not ref_str or ref_str.startswith(("http://", "https://", "font/")):
                        continue
                    if ref_str.lower() in RENPY_BUILTIN_ASSETS:
                        continue
                    if "[" in ref_str or "]" in ref_str or "%" in ref_str or "{" in ref_str:
                        continue

                    clean_ref = ref_str.lstrip("/")
                    if clean_ref.startswith("game/"):
                        clean_ref = clean_ref[5:]

                    _, ext = os.path.splitext(clean_ref)
                    ext_lower = ext.lower()

                    is_asset_path = (
                        clean_ref.startswith(("images/", "audio/", "gui/", "fonts/", "movies/"))
                        or ext_lower in ASSET_EXTENSIONS
                    )

                    if not is_asset_path:
                        continue

                    candidates = [clean_ref]
                    if not clean_ref.startswith(("images/", "audio/", "gui/", "fonts/", "movies/")):
                        if ext_lower in {".ogg", ".mp3", ".wav", ".opus", ".flac"}:
                            candidates.append(f"audio/{clean_ref}")
                        elif ext_lower in {".png", ".jpg", ".jpeg", ".webp", ".gif"}:
                            candidates.append(f"images/{clean_ref}")
                            candidates.append(f"gui/{clean_ref}")

                    matched_exact = False
                    matched_case_mismatch: Optional[Tuple[str, str]] = None

                    for cand in candidates:
                        if cand in exact_files:
                            matched_exact = True
                            break
                        elif cand.lower() in lower_files:
                            matched_case_mismatch = (cand, lower_files[cand.lower()])

                    if matched_exact:
                        continue

                    if matched_case_mismatch:
                        ref_cand, actual_on_disk = matched_case_mismatch
                        issues.append(CheckIssue(
                            file=rel_script_path,
                            line=line_idx,
                            checker="asset-check",
                            issue_type="case_mismatch",
                            message=f"Case sensitivity mismatch: '{ref_str}' referenced in script, but file on disk is '{actual_on_disk}'.",
                            suggestion=f"Change script reference to match exact disk casing: '{actual_on_disk}'.",
                            code_snippet=line.strip()
                        ))
                    else:
                        issues.append(CheckIssue(
                            file=rel_script_path,
                            line=line_idx,
                            checker="asset-check",
                            issue_type="missing_asset",
                            message=f"Missing asset file: '{ref_str}' does not exist under 'game/'.",
                            suggestion=f"Verify file path or place asset at 'game/{clean_ref}'.",
                            code_snippet=line.strip()
                        ))

    return issues


def check_save_rollback(project_dir: str) -> List[CheckIssue]:
    """
    Scans .rpy files for dynamic state variables initialized inside init python:
    or init: blocks via standard assignment (var = ...) instead of Ren'Py's
    default keyword.
    """
    issues: List[CheckIssue] = []
    game_dir = os.path.join(project_dir, "game")
    if not os.path.exists(game_dir):
        return issues

    ASSIGNMENT_REGEX = re.compile(r'^\s*([a-zA-Z_][a-zA-Z0-9_]*)\s*(=|\+=|-=|\*=|/=)\s*[^=]')

    for root, _, files in os.walk(game_dir):
        for file in files:
            if not file.endswith(".rpy") or file.endswith(".rpyc"):
                continue

            file_path = os.path.join(root, file)
            rel_script_path = os.path.relpath(file_path, project_dir).replace("\\", "/")

            try:
                with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                    lines = f.readlines()
            except OSError:
                continue

            in_init_python = False
            init_indent = 0
            child_indent: Optional[int] = None

            for line_idx, line in enumerate(lines, start=1):
                if _should_ignore(line, "rollback-check"):
                    continue

                stripped = line.strip()
                if not stripped or stripped.startswith("#"):
                    continue

                current_indent = len(line) - len(line.lstrip(" "))

                if re.match(r'^\s*init\s*(\d+)?\s*(python)?:', line):
                    in_init_python = True
                    init_indent = current_indent
                    child_indent = None
                    continue

                if in_init_python:
                    if current_indent <= init_indent:
                        in_init_python = False
                        child_indent = None
                        continue

                    if child_indent is None:
                        child_indent = current_indent

                    if current_indent == child_indent:
                        if stripped.startswith((
                            "class ", "def ", "import ", "from ", "pass", "@", "return",
                            "try:", "except", "finally:", "if ", "elif ", "else:", "for ", "while "
                        )):
                            continue

                        match = ASSIGNMENT_REGEX.match(line)
                        if match:
                            var_name = match.group(1)

                            if (
                                var_name.isupper()
                                or var_name.startswith(SAFE_ASSIGNMENT_PREFIXES)
                                or var_name.startswith("__")
                                or var_name in ("__all__", "build", "config", "gui")
                            ):
                                continue

                            issues.append(CheckIssue(
                                file=rel_script_path,
                                line=line_idx,
                                checker="rollback-check",
                                issue_type="rollback_state_assignment",
                                message=f"Dynamic state variable '{var_name}' initialized inside init python block. "
                                        f"Variables declared inside init python are not saved or tracked for rollback.",
                                suggestion=f"Move declaration outside init python and use 'default {var_name} = ...'.",
                                code_snippet=stripped
                            ))

    return issues


def run_all_checks(project_dir: str) -> List[CheckIssue]:
    """Runs all static checks and returns aggregated issue list."""
    issues = []
    issues.extend(check_asset_integrity(project_dir))
    issues.extend(check_save_rollback(project_dir))
    return issues


if __name__ == "__main__":
    target_dir = sys.argv[1] if len(sys.argv) > 1 else os.getcwd()
    all_issues = run_all_checks(target_dir)
    print(f"Found {len(all_issues)} issue(s).")
    for issue in all_issues:
        print(f"[{issue.checker}] {issue.file}:{issue.line} - {issue.message}")
