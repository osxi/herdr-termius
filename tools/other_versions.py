"""Runs the tests in a container with Python 3.9, the oldest supported version, and zsh.

    python3 tools/other_versions.py

Needs Docker. The tests run without a network, on a read-only view of this checkout.
"""

import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
IMAGE = "herdr-termius-other-versions"
MODULES_AT_ONCE = 4


def build():
    recipe = (ROOT / "tools" / "other_versions.Dockerfile").read_bytes()
    subprocess.run(["docker", "build", "--quiet", "--tag", IMAGE, "-"], input=recipe, check=True)


def test(module):
    mount = ["--volume", f"{ROOT}:/src:ro", "--workdir", "/src"]
    isolation = ["--rm", "--network", "none", "--user", f"{os.getuid()}:{os.getgid()}"]
    python = ["python", "-B", "-m", "unittest", module]
    command = ["docker", "run", *isolation, *mount, IMAGE, *python]
    return subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)


def main():
    build()
    modules = [f"tests.{path.stem}" for path in sorted((ROOT / "tests").glob("test_*.py"))]
    with ThreadPoolExecutor(MODULES_AT_ONCE) as pool:
        results = list(pool.map(test, modules))
    for module, result in zip(modules, results):
        summary = result.stdout.strip().splitlines()[-1]
        print(result.stdout if result.returncode else f"{module}: {summary}")
    sys.exit(any(result.returncode for result in results))


if __name__ == "__main__":
    main()
