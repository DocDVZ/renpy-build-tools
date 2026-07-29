# manage.py
import datetime
import os
import re
import subprocess
import sys
import time

# Resolve project root path dynamically based on script location
PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))

def load_env() -> dict[str, str]:
    """Parses a local .env file in the project directory."""
    env = {}
    env_path = os.path.join(PROJECT_DIR, ".env")
    if os.path.exists(env_path):
        with open(env_path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("#"):
                    continue
                if "=" in line:
                    k, v = line.split("=", 1)
                    env[k.strip()] = v.strip().strip('"').strip("'")
    return env

# Resolve environment variables from local .env or system OS environment
env_vars = load_env()

# 1. SDK Root Path
SDK_DIR = env_vars.get("RENPY_SDK") or os.environ.get("RENPY_SDK") or r"C:\renpy\renpy-8.5.3-sdk"

# 2. Game Directory Path (default: game)
def get_game_dir() -> str:
    raw_dir = env_vars.get("RENPY_GAME_DIR") or os.environ.get("RENPY_GAME_DIR") or "game"
    return raw_dir if os.path.isabs(raw_dir) else os.path.join(PROJECT_DIR, raw_dir)

# 3. Tests Directory Path (default: game/scripts/tests)
def get_tests_dir() -> str:
    raw_dir = env_vars.get("RENPY_TESTS_DIR") or os.environ.get("RENPY_TESTS_DIR") or os.path.join("game", "scripts", "tests")
    return raw_dir if os.path.isabs(raw_dir) else os.path.join(PROJECT_DIR, raw_dir)

# 4. Default Test Timeout in seconds (default: 30.0)
def get_default_timeout() -> float:
    raw_timeout = env_vars.get("RENPY_TEST_TIMEOUT") or os.environ.get("RENPY_TEST_TIMEOUT")
    if raw_timeout:
        try:
            return float(raw_timeout)
        except ValueError:
            pass
    return 30.0

# 5. Management Libraries Directory Path (default: game/libs/manage)
def get_manage_lib_dir() -> str:
    raw_dir = env_vars.get("RENPY_MANAGE_LIB_DIR") or os.environ.get("RENPY_MANAGE_LIB_DIR") or os.path.join("game", "libs", "manage")
    return raw_dir if os.path.isabs(raw_dir) else os.path.join(PROJECT_DIR, raw_dir)

def get_sdk_paths() -> dict[str, str]:
    """Resolves SDK binaries depending on the OS platform."""
    is_windows = sys.platform.startswith("win")
    is_mac = sys.platform == "darwin"
    
    renpy_exe = ""
    python_exe = ""
    renpy_py = os.path.join(SDK_DIR, "renpy.py")
    
    if is_windows:
        renpy_exe = os.path.join(SDK_DIR, "renpy.exe")
        python_exe = os.path.join(SDK_DIR, "lib", "py3-windows-x86_64", "python.exe")
        if not os.path.exists(python_exe):
            lib_dir = os.path.join(SDK_DIR, "lib")
            if os.path.exists(lib_dir):
                for sub in os.listdir(lib_dir):
                    candidate = os.path.join(lib_dir, sub, "python.exe")
                    if os.path.exists(candidate):
                        python_exe = candidate
                        break
    elif is_mac:
        renpy_exe = os.path.join(SDK_DIR, "Ren'Py.app", "Contents", "MacOS", "Ren'Py")
        lib_dir = os.path.join(SDK_DIR, "lib")
        if os.path.exists(lib_dir):
            for sub in os.listdir(lib_dir):
                if "mac-" in sub:
                    candidate = os.path.join(lib_dir, sub, "python")
                    if os.path.exists(candidate):
                        python_exe = candidate
                        break
    else:  # Linux/Unix
        renpy_exe = os.path.join(SDK_DIR, "renpy.sh")
        lib_dir = os.path.join(SDK_DIR, "lib")
        if os.path.exists(lib_dir):
            for sub in os.listdir(lib_dir):
                if "linux-" in sub:
                    candidate = os.path.join(lib_dir, sub, "python")
                    if os.path.exists(candidate):
                        python_exe = candidate
                        break
                        
    if not renpy_exe or not os.path.exists(renpy_exe):
        renpy_exe = "renpy.exe" if is_windows else "renpy.sh"
    if not python_exe or not os.path.exists(python_exe):
        python_exe = sys.executable
        
    return {
        "renpy_exe": renpy_exe,
        "python_exe": python_exe,
        "renpy_py": renpy_py
    }

def cmd_verify() -> None:
    """Checks the validity of paths and environment configuration."""
    print("=== Ren'Py Environment Verification ===")
    print(f"Project Path (Detected): {PROJECT_DIR}")
    
    # Check .env
    env_path = os.path.join(PROJECT_DIR, ".env")
    if os.path.exists(env_path):
        print(f"[OK] Found local config at: {env_path}")
    else:
        print("[WARNING] Local .env file not found in project root. Will fallback to env vars or default paths.")
        print("          (Copy .env.example to .env and configure environment parameters)")
        
    # Check SDK Dir
    print(f"SDK Path: {SDK_DIR}")
    if os.path.exists(SDK_DIR):
        print("[OK] SDK Directory exists.")
    else:
        print(f"[ERROR] SDK Directory does not exist: '{SDK_DIR}'")
        print("Please configure 'RENPY_SDK' in a local '.env' file or set RENPY_SDK in your environment.")
        sys.exit(1)

    # Check Game & Tests Dirs
    game_dir = get_game_dir()
    tests_dir = get_tests_dir()
    print(f"Game Path: {game_dir}")
    if os.path.exists(game_dir):
        print("[OK] Game Directory exists.")
    else:
        print(f"[WARNING] Game Directory does not exist yet at '{game_dir}'.")

    print(f"Tests Path: {tests_dir}")
    if os.path.exists(tests_dir):
        print("[OK] Tests Directory exists.")
    else:
        print(f"[INFO] Tests Directory not found at '{tests_dir}'. (Create it or set RENPY_TESTS_DIR in .env)")

    manage_lib_dir = get_manage_lib_dir()
    print(f"Manage Lib Path: {manage_lib_dir}")
    if os.path.exists(manage_lib_dir):
        print("[OK] Manage Lib Directory exists.")
    else:
        print(f"[INFO] Manage Lib Directory not found at '{manage_lib_dir}'. (Create it or set RENPY_MANAGE_LIB_DIR in .env)")

    paths = get_sdk_paths()
    errs = 0
    for name, path in paths.items():
        if os.path.exists(path):
            print(f"[OK] Found {name}: {path}")
        else:
            print(f"[ERROR] Missing {name}: {path}")
            errs += 1
            
    if errs == 0:
        print("\n[SUCCESS] Environment is fully valid and configured correctly!")
    else:
        print(f"\n[ERROR] Found {errs} issues with path resolution.")
        sys.exit(1)

def cmd_run() -> None:
    """Launches the Ren'Py project."""
    paths = get_sdk_paths()
    cmd = [paths["renpy_exe"], PROJECT_DIR, "run"]
    print(f"[Runner] Executing: {' '.join(cmd)}")
    subprocess.run(cmd, check=False)

def cmd_lint() -> None:
    """Lints the Ren'Py project."""
    paths = get_sdk_paths()
    cmd = [paths["renpy_exe"], PROJECT_DIR, "lint"]
    print(f"[Runner] Executing: {' '.join(cmd)}")
    result = subprocess.run(cmd, check=False)
    if result.returncode != 0:
        sys.exit(result.returncode)
    print(f"[Runner] No lint problems found.")

def cmd_warp(warp_line: str) -> None:
    """Warps the Ren'Py project to a specific file and line."""
    paths = get_sdk_paths()
    cmd = [paths["renpy_exe"], PROJECT_DIR, "warp", warp_line]
    print(f"[Runner] Executing: {' '.join(cmd)}")
    subprocess.run(cmd, check=False)

def discover_test_suites(exclude_e2e: bool = False) -> list[str]:
    """Scans the configured tests directory for defined testsuites."""
    tests_dir = get_tests_dir()
    suites = []
    if os.path.exists(tests_dir):
        suite_pattern = re.compile(r"testsuite\s+(\w+):")
        for root, _, files in os.walk(tests_dir):
            for file in files:
                if file.endswith(".rpy") and not file.endswith(".rpyc"):
                    file_path = os.path.join(root, file)
                    with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                        for line in f:
                            m = suite_pattern.search(line)
                            if m:
                                suite_name = m.group(1)
                                if suite_name not in suites:
                                    suites.append(suite_name)
    if exclude_e2e:
        suites = [s for s in suites if "e2e" not in s.lower()]
    return suites

def cmd_test_single(test_suite: str, no_kill: bool = False, timeout: float = None, silent: bool = False) -> bool:
    """Executes a single test suite with timeout and auto-termination. Returns True if passed."""
    if timeout is None:
        timeout = get_default_timeout()

    paths = get_sdk_paths()
    python_exe = paths["python_exe"]
    renpy_py = paths["renpy_py"]
    
    proc_env = os.environ.copy()
    cmd = [python_exe, renpy_py, PROJECT_DIR, "test", test_suite]

    mode_str = " (no-kill mode)" if no_kill else ""
    silent_str = " (silent mode)" if silent else ""
    if not silent:
        print(f"[Runner] Starting Ren'Py tests for suite: '{test_suite}' (timeout: {timeout}s){mode_str}{silent_str}")
        print(f"[Runner] Command: {' '.join(cmd)}")
        print("-" * 60)
    
    process = subprocess.Popen(
        cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        bufsize=1,
        env=proc_env
    )
    
    start_time = time.time()
    
    current_test = None
    current_test_failed = False
    test_buffer = []
    any_test_failed = False
    clean_termination = False
    
    try:
        for line in iter(process.stdout.readline, ''):
            stripped_line = line.strip()
            
            start_match = re.match(r"^\[rpytest\]\s+\[exc\]\s+-\s+(\w+)\s*$", stripped_line)
            end_match = re.match(r"^\[rpytest\]\s+\[exc\]\s+-\s+(\w+)\s+\((\d+\.\d+)\s*s\)\s*$", stripped_line)
            
            if start_match:
                current_test = start_match.group(1)
                current_test_failed = False
                test_buffer = []
                continue
                
            if current_test:
                if any(
                    marker in stripped_line
                    for marker in ["AssertionError", "Full traceback:", "During testcase execution:", "==="]
                ):
                    current_test_failed = True
                    any_test_failed = True
                
                if end_match and current_test == end_match.group(1):
                    if current_test_failed:
                        status_str = " \033[91m[FAILED]\033[0m"
                        for buf_line in test_buffer:
                            print(buf_line, end='', flush=True)
                        print(line.rstrip('\r\n') + status_str, flush=True)
                    else:
                        status_str = " \033[92m[PASSED]\033[0m"
                        if not silent:
                            for buf_line in test_buffer:
                                print(buf_line, end='', flush=True)
                            print(line.rstrip('\r\n') + status_str, flush=True)
                    current_test = None
                    current_test_failed = False
                    test_buffer = []
                else:
                    test_buffer.append(line)
            else:
                if not silent or any(
                    marker in stripped_line for marker in [
                        "[rpytest] Test outcomes",
                        "[rpytest] Test suites:",
                        "[rpytest] Test cases",
                        "[rpytest] Test hooks",
                        "[rpytest] Assertions",
                        "[rpytest] Time:",
                        "[rpytest] Status:"
                    ]
                ):
                    print(line, end='', flush=True)
            
            if not no_kill:
                if "[rpytest] Status:" in line:
                    if "FAILED" in line or "ERROR" in line:
                        any_test_failed = True
                    if not silent:
                        print("\n[Runner] Test execution completed. Terminating Ren'Py process...")
                    clean_termination = True
                    process.terminate()
                    break
                    
                if time.time() - start_time > timeout:
                    print(f"\n[Runner] Timeout of {timeout}s reached. Terminating Ren'Py process...")
                    process.terminate()
                    any_test_failed = True
                    break
    except KeyboardInterrupt:
        print("\n[Runner] Interrupted by user. Terminating process...")
        process.terminate()
    finally:
        try:
            process.kill()
        except OSError:
            pass
        rc = process.wait()
        if not silent:
            print("-" * 60)
            print("[Runner] Execution finished.")
        if rc != 0 and not clean_termination:
            any_test_failed = True
            
    return not any_test_failed

def cmd_test(test_suite: str = "global", no_kill: bool = False, exclude_e2e: bool = False, timeout: float = None, silent: bool = False) -> None:
    """Executes test suite(s). If exclude_e2e is True, discovers and runs all non-E2E testsuites."""
    if timeout is None:
        timeout = get_default_timeout()

    if exclude_e2e:
        suites = discover_test_suites(exclude_e2e=True)
        if not silent:
            print(f"[Runner] Excluding E2E test suites. Discovered {len(suites)} non-E2E suite(s): {suites}")
        overall_success = True
        for suite in suites:
            success = cmd_test_single(suite, no_kill=no_kill, timeout=timeout, silent=silent)
            if not success:
                overall_success = False
        if not overall_success:
            sys.exit(1)
    else:
        success = cmd_test_single(test_suite, no_kill=no_kill, timeout=timeout, silent=silent)
        if not success:
            sys.exit(1)

def cmd_clean(verbose: bool = False) -> None:
    """Removes compiled Ren'Py (*.rpyc) and Python (*.pyc) files from the project directory."""
    clean_extensions = {".rpyc", ".rpymc", ".rpyb", ".pyc", ".pyo"}
    ignore_dirs = {".git", ".venv", "venv", ".idea", ".vscode"}
    
    print("=== Ren'Py Compiled Files Cleanup ===")
    deleted_count = 0
    total_bytes_freed = 0
    deleted_by_ext: dict[str, int] = {}
    
    for root, dirs, files in os.walk(PROJECT_DIR):
        dirs[:] = [d for d in dirs if d not in ignore_dirs]
        for file in files:
            _, ext = os.path.splitext(file)
            ext_lower = ext.lower()
            if ext_lower in clean_extensions:
                file_path = os.path.join(root, file)
                rel_path = os.path.relpath(file_path, PROJECT_DIR)
                try:
                    file_size = os.path.getsize(file_path)
                    os.remove(file_path)
                    deleted_count += 1
                    total_bytes_freed += file_size
                    deleted_by_ext[ext_lower] = deleted_by_ext.get(ext_lower, 0) + 1
                    if verbose:
                        print(f"[Clean] Removed: {rel_path}")
                except OSError as e:
                    print(f"[ERROR] Failed to remove {rel_path}: {e}")

    print("\n=== Cleanup Summary ===")
    print(f"Total files deleted: {deleted_count}")
    if deleted_by_ext:
        ext_summary = ", ".join(f"{ext}: {count}" for ext, count in sorted(deleted_by_ext.items()))
        print(f"Breakdown by extension: {ext_summary}")
    
    if total_bytes_freed >= 1024 * 1024:
        size_str = f"{total_bytes_freed / (1024 * 1024):.2f} MB"
    elif total_bytes_freed >= 1024:
        size_str = f"{total_bytes_freed / 1024:.2f} KB"
    else:
        size_str = f"{total_bytes_freed} Bytes"
    print(f"Total space freed: {size_str}")

def cmd_setup() -> None:
    """Configures project settings (e.g., git hooks) and runs verification."""
    print("=== Ren'Py Project Setup ===")
    try:
        subprocess.run(["git", "config", "core.hooksPath", ".githooks"], check=True)
        print("[OK] Configured Git to use '.githooks/' directory for hooks.")
    except (subprocess.CalledProcessError, OSError) as e:
        print(f"[ERROR] Failed to configure Git hooks path: {e}")
        print("Please ensure Git is installed and you are inside a Git repository.")
        sys.exit(1)
        
    print("\nRunning verification tests...")
    cmd_verify()

def cmd_check() -> None:
    """Runs Ren'Py static analysis checkers (asset integrity & save/rollback bug detector)."""
    print("=== Ren'Py Custom Static Analysis Checkers ===")
    
    candidate_dirs = [
        get_manage_lib_dir(),
        os.path.join(PROJECT_DIR, "game", "libs", "manage"),
        PROJECT_DIR,
        os.path.join(PROJECT_DIR, "tools"),
        os.path.join(PROJECT_DIR, "game", "scripts", "utils"),
    ]
    
    found_dir = None
    for c_dir in candidate_dirs:
        if os.path.exists(os.path.join(c_dir, "static_checks.py")):
            found_dir = c_dir
            break
            
    if not found_dir:
        print("\033[91m[ERROR] Could not locate 'static_checks.py'. Please configure 'RENPY_MANAGE_LIB_DIR' or place it in 'game/libs/manage/'.\033[0m")
        sys.exit(1)
        
    if found_dir not in sys.path:
        sys.path.insert(0, found_dir)
    
    import static_checks
    
    target_dir = get_game_dir()
    issues = static_checks.run_all_checks(target_dir)
    
    if not issues:
        print("\033[92m[SUCCESS] No static analysis issues found!\033[0m")
        return

    print(f"\033[91m[ERROR] Found {len(issues)} static analysis issue(s):\033[0m\n")
    for issue in issues:
        checker_badge = f"\033[93m[{issue.checker}]\033[0m"
        loc = f"\033[36m{issue.file}:{issue.line}\033[0m"
        print(f"{checker_badge} {loc}: {issue.message}")
        if issue.code_snippet:
            enc = sys.stdout.encoding or "utf-8"
            safe_snippet = issue.code_snippet.encode(enc, errors="replace").decode(enc, errors="replace")
            print(f"   Line: {safe_snippet}")
        print(f"   Fix:  {issue.suggestion}\n")
        
    sys.exit(1)

def cmd_bump(part_or_ver: str = "minor") -> None:
    """Bumps project version, today's date stamp, and updates VERSION, README.md, and script.rpy."""
    version_file = os.path.join(PROJECT_DIR, "VERSION")
    current_ver = "0.1"
    if os.path.exists(version_file):
        with open(version_file, "r", encoding="utf-8") as f:
            current_ver = f.read().strip() or "0.1"

    target = part_or_ver.lower()
    m = re.match(r'^(\d+)\.(\d+)(?:\.(\d+))?$', current_ver)
    if m:
        major, minor = int(m.group(1)), int(m.group(2))
        patch = int(m.group(3)) if m.group(3) is not None else 0
    else:
        major, minor, patch = 0, 1, 0

    if target == "major":
        new_ver = f"{major + 1}.0"
    elif target == "minor":
        new_ver = f"{major}.{minor + 1}"
    elif target == "patch":
        new_ver = f"{major}.{minor}.{patch + 1}"
    elif re.match(r'^\d+\.\d+(\.\d+)?$', part_or_ver):
        new_ver = part_or_ver
    else:
        new_ver = f"{major}.{minor + 1}"

    today_stamp = datetime.date.today().strftime("%Y%m%d")

    print(f"=== Bumping Version: {current_ver} -> {new_ver} ({today_stamp}) ===")

    with open(version_file, "w", encoding="utf-8") as f:
        f.write(f"{new_ver}\n")
    print(f"[OK] Updated VERSION file to '{new_ver}'")

    readme_path = os.path.join(PROJECT_DIR, "README.md")
    if os.path.exists(readme_path):
        with open(readme_path, "r", encoding="utf-8") as f:
            readme_content = f.read()

        readme_content = re.sub(r'# Ren\'Py Build Tools v[^\s]+ 🚀', f"# Ren'Py Build Tools v{new_ver} 🚀", readme_content)
        badge_pattern = r'\[!\[Version: [^\]]+\]\(https://img\.shields\.io/badge/version-[^%]+%20%28\d{8}%29-blue\.svg\?style=flat-square\)\]\(README\.md\)'
        new_badge_ver = new_ver.replace('-', '--')
        new_badge = f"[![Version: {new_ver}](https://img.shields.io/badge/version-{new_badge_ver}%20%28{today_stamp}%29-blue.svg?style=flat-square)](README.md)"

        if re.search(badge_pattern, readme_content):
            readme_content = re.sub(badge_pattern, new_badge, readme_content)
        elif "# " in readme_content:
            readme_content = re.sub(r'(# [^\n]+\n)', r'\1\n' + new_badge + '\n', readme_content, count=1)

        with open(readme_path, "w", encoding="utf-8") as f:
            f.write(readme_content)
        print(f"[OK] Updated README.md title and version badge ({new_ver} - {today_stamp})")

    script_rpy = os.path.join(PROJECT_DIR, "game", "script.rpy")
    if os.path.exists(script_rpy):
        with open(script_rpy, "r", encoding="utf-8") as f:
            script_content = f.read()

        script_content = re.sub(r'define config\.version = "[^"]+"', f'define config.version = "{new_ver}"', script_content)
        with open(script_rpy, "w", encoding="utf-8") as f:
            f.write(script_content)
        print(f"[OK] Updated game/script.rpy config.version to '{new_ver}'")

    print(f"\n\033[92m[SUCCESS] Version successfully bumped to {new_ver} ({today_stamp})!\033[0m")

def print_help() -> None:
    default_timeout = get_default_timeout()
    print(f"""Ren'Py CLI Runner Utility

Usage:
  python manage.py run                 Launch the game normally
  python manage.py lint                Run Ren'Py built-in static analysis
  python manage.py check               Run custom static analysis checkers (asset integrity, rollback)
  python manage.py clean [-v|--verbose] Clean compiled Ren'Py (*.rpyc) and Python files
  python manage.py warp <scene:line>   Launch the game directly at a script line
  python manage.py bump [part]         Bump version & date stamp in VERSION, README.md, script.rpy (minor|major|patch)
  python manage.py test [suite]        Run tests (default suite: global)
                                       Options:
                                         -s, --silent     Suppress output for passing tests, print only failures & statistics
                                         --exclude-e2e    Run all testsuites except E2E UI testsuites
                                         --no-kill        Keep the process alive for manual runs/validation
                                         --timeout <sec>  Set safety timeout in seconds (default: {default_timeout}s)
  python manage.py verify              Verify paths, .env, and binary dependencies
  python manage.py setup               Configure shared git hooks and verify the project environment
""")

def main() -> None:
    if len(sys.argv) < 2:
        print_help()
        sys.exit(1)
        
    cmd = sys.argv[1].lower()
    
    if cmd == "verify":
        cmd_verify()
    elif cmd == "setup":
        cmd_setup()
    elif cmd == "run":
        cmd_run()
    elif cmd == "clean":
        args = sys.argv[2:]
        verbose = "-v" in args or "--verbose" in args
        cmd_clean(verbose=verbose)
    elif cmd == "check":
        cmd_check()
    elif cmd == "lint":
        cmd_lint()
    elif cmd == "warp":
        if len(sys.argv) < 3:
            print("[Error] Missing warp destination. Format: game/scripts/...:line")
            sys.exit(1)
        cmd_warp(sys.argv[2])
    elif cmd == "bump":
        part = sys.argv[2] if len(sys.argv) > 2 else "minor"
        cmd_bump(part)
    elif cmd == "test":
        args = sys.argv[2:]
        no_kill = False
        exclude_e2e = False
        silent = False
        timeout = None
        
        if "-s" in args:
            silent = True
            args.remove("-s")
        if "--silent" in args:
            silent = True
            args.remove("--silent")
        if "--no-kill" in args:
            no_kill = True
            args.remove("--no-kill")
        if "--exclude-e2e" in args:
            exclude_e2e = True
            args.remove("--exclude-e2e")
            
        for arg in list(args):
            if arg.startswith("--timeout="):
                try:
                    timeout = float(arg.split("=", 1)[1])
                    args.remove(arg)
                except ValueError:
                    pass
            elif arg == "--timeout" and args.index(arg) + 1 < len(args):
                idx = args.index(arg)
                try:
                    timeout = float(args[idx + 1])
                    args.pop(idx + 1)
                    args.pop(idx)
                except ValueError:
                    pass
                    
        suite = args[0] if args else "global"
        cmd_test(suite, no_kill=no_kill, exclude_e2e=exclude_e2e, timeout=timeout, silent=silent)
    else:
        print(f"[Error] Unknown command: '{cmd}'\n")
        print_help()
        sys.exit(1)

if __name__ == "__main__":
    main()
