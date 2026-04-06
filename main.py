from __future__ import annotations

import argparse
import datetime
import os
import platform
import shutil
import subprocess
from pathlib import Path


DEFAULT_COMMANDS = {
    "date.txt": ["date"],
    "hostname.txt": ["hostname"],
    "uname.txt": ["uname", "-a"],
    "uptime.txt": ["uptime"],
    "df_h.txt": ["df", "-h"],
    "free_m.txt": ["free", "-m"],
    "ss_lntp.txt": ["ss", "-lntp"],
    "systemctl_failed.txt": ["systemctl", "--failed"],
    "journalctl_err.txt": ["journalctl", "-p", "err", "-n", "50"],
}


def run_command(command: list[str]) -> str:
    """
    Run a command and return stdout/stderr as text.
    """
    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            check=False,
        )
    except FileNotFoundError:
        return f"Command not found: {' '.join(command)}\n"
    except Exception as exc:
        return f"Failed to run command: {' '.join(command)}\nError: {exc}\n"

    output_lines = [
        f"$ {' '.join(command)}",
        "",
        f"[exit_code] {result.returncode}",
        "",
    ]

    if result.stdout:
        output_lines.append("[stdout]")
        output_lines.append(result.stdout.rstrip())
        output_lines.append("")

    if result.stderr:
        output_lines.append("[stderr]")
        output_lines.append(result.stderr.rstrip())
        output_lines.append("")

    if not result.stdout and not result.stderr:
        output_lines.append("(no output)")
        output_lines.append("")

    return "\n".join(output_lines) + "\n"


def write_text_file(path: Path, content: str) -> None:
    path.write_text(content, encoding="utf-8")


def make_output_dir(base_dir: Path) -> Path:
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    output_dir = base_dir / f"snapshot_{timestamp}"
    output_dir.mkdir(parents=True, exist_ok=True)
    return output_dir


def write_metadata(output_dir: Path) -> None:
    metadata = [
        f"created_at: {datetime.datetime.now().isoformat()}",
        f"platform: {platform.platform()}",
        f"python_version: {platform.python_version()}",
        f"current_user: {os.getenv('USER') or os.getenv('USERNAME') or 'unknown'}",
        f"cwd: {Path.cwd()}",
    ]
    write_text_file(output_dir / "metadata.txt", "\n".join(metadata) + "\n")


def filter_available_commands(commands: dict[str, list[str]]) -> dict[str, list[str]]:
    """
    Keep commands whose executable exists in PATH.
    """
    available = {}
    for filename, command in commands.items():
        executable = command[0]
        if shutil.which(executable):
            available[filename] = command
        else:
            available[filename] = command
    return available


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Collect a simple system snapshot and save outputs to files."
    )
    parser.add_argument(
        "--output-dir",
        default="runs",
        help="Base directory for snapshot outputs (default: runs)",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()

    base_dir = Path(args.output_dir)
    output_dir = make_output_dir(base_dir)

    print(f"Output directory: {output_dir}")

    write_metadata(output_dir)

    commands = filter_available_commands(DEFAULT_COMMANDS)

    for filename, command in commands.items():
        print(f"- collecting: {filename}")
        output = run_command(command)
        write_text_file(output_dir / filename, output)

    print("Done.")


if __name__ == "__main__":
    main()