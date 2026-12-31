"""Runs the tests in a container with Python 3.9, the oldest supported version, and zsh.

    python3 tools/other_versions.py

Needs Docker. The tests run without a network, on a read-only view of this checkout.
"""

import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
IMAGE = "herdr-termius-other-versions"


def build():
    recipe = (ROOT / "tools" / "other_versions.Dockerfile").read_bytes()
    subprocess.run(["docker", "build", "--quiet", "--tag", IMAGE, "-"], input=recipe, check=True)


def test():
    mount = ["--volume", f"{ROOT}:/src:ro", "--workdir", "/src"]
    isolation = ["--rm", "--network", "none", "--user", f"{os.getuid()}:{os.getgid()}"]
    environment = ["--env", "PYTHONDONTWRITEBYTECODE=1"]
    command = ["docker", "run", *isolation, *environment, *mount, IMAGE]
    return subprocess.run([*command, "python", "tools/run_tests.py"]).returncode


def main():
    build()
    sys.exit(test())


if __name__ == "__main__":
    main()
