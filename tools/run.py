#!/usr/bin/env python
"""Cross-platform task runner (works in PowerShell, cmd, bash).  Usage: python tools/run.py <task>
tasks: setup | cad | test | calcs | clean"""
import os
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PY = sys.executable


def run(args, cwd=ROOT):
    print(">", " ".join(args))
    rc = subprocess.call(args, cwd=cwd)
    if rc:
        sys.exit(rc)


def main():
    task = sys.argv[1] if len(sys.argv) > 1 else "help"
    if task == "setup":
        run([PY, "-m", "pip", "install", "-r", "requirements.txt"])
    elif task == "cad":
        run([PY, "build.py", os.path.join("..", "..", "config", "scanner_params.yaml"), os.path.join("..", "..", "hardware", "out")],
            cwd=os.path.join(ROOT, "hardware", "cad"))
    elif task == "test":
        run([PY, "-m", "pytest", "-q", os.path.join("hardware", "tests")])
    elif task == "calcs":
        run([PY, os.path.join("tools", "eng_calcs.py")])
    elif task == "clean":
        shutil.rmtree(os.path.join(ROOT, "hardware", "out"), ignore_errors=True)
    else:
        print(__doc__)


if __name__ == "__main__":
    main()
