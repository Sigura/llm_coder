"""Versions of the interpreters and tools the hidden tests run with, for result files."""
import shutil
import subprocess

COMMANDS = {
    "python3": ["python3", "--version"],
    "bash": ["bash", "--version"],
    "awk": ["awk", "-W", "version"],
    "kotlinc": ["kotlinc", "-version"],
    "java": ["java", "-version"],
}


def tool_versions(python: str = "python3") -> dict[str, str | None]:
    """First output line of each tool's version command, with its path; None when the tool is not on PATH."""
    out = {}
    for name, cmd in COMMANDS.items():
        cmd = [python, *cmd[1:]] if name == "python3" else cmd
        path = shutil.which(cmd[0])
        if path is None:
            out[name] = None
            continue
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
        lines = [l for l in (proc.stdout + proc.stderr).splitlines() if l.strip() and not l.startswith("warning:")]
        out[name] = f"{lines[-1 if name == 'kotlinc' else 0].strip()} ({path})"
    return out


if __name__ == "__main__":
    for k, v in tool_versions().items():
        print(f"{k}: {v}")
