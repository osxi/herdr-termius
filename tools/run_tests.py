"""Runs the tests with one process for each test class, several at once.

    python3 tools/run_tests.py

RAVDO_JOBS sets how many processes run at once. A class has its own process, so `setUpModule`
runs once for each class and a `load_tests` filter has no effect.
"""

import os
import re
import subprocess
import sys
import time
import unittest
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed

MOST_BY_DEFAULT = 8
RAN = re.compile(r"^Ran (\d+) tests? in", re.MULTILINE)
SKIPPED = re.compile(r"^(?:OK|FAILED) \(.*?skipped=(\d+)", re.MULTILINE)


def processes_at_once(environ, cpus):
    asked = environ.get("RAVDO_JOBS", "")
    if asked.isdigit() and int(asked):
        return int(asked)
    return min(cpus or 1, MOST_BY_DEFAULT)


def each_test(suite):
    for item in suite:
        if isinstance(item, unittest.TestSuite):
            yield from each_test(item)
        else:
            yield item


def skips_its_whole_module(test):
    return f"{type(test).__module__}.{type(test).__name__}" == "unittest.loader.ModuleSkipped"


def class_name(test):
    return f"{type(test).__module__}.{type(test).__qualname__}"


def run_class(name):
    command = [sys.executable, "-u", "-m", "unittest", name]
    start = time.monotonic()
    done = subprocess.run(
        command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace"
    )
    return done, time.monotonic() - start


def last_number(pattern, text):
    found = pattern.findall(text)
    return int(found[-1]) if found else 0


def run_classes(names, at_once):
    ran = skipped = 0
    failed = []
    with ThreadPoolExecutor(at_once) as pool:
        running = {pool.submit(run_class, name): name for name in names}
        for future in as_completed(running):
            name = running[future]
            done, seconds = future.result()
            ran += last_number(RAN, done.stdout)
            skipped += last_number(SKIPPED, done.stdout)
            if done.returncode or not RAN.search(done.stdout):
                failed.append(name)
                print(f"{name}: FAILED, exit code {done.returncode}\n{done.stdout}", flush=True)
            else:
                print(f"{name}: {seconds:.1f}s", flush=True)
    return ran, skipped, sorted(failed)


def main():
    start = time.monotonic()
    loader = unittest.TestLoader()
    tests = list(each_test(loader.discover("tests", top_level_dir=".")))
    if loader.errors:
        sys.exit("\n".join(loader.errors))
    if not tests:
        sys.exit("No tests found")
    skipped_modules = sum(map(skips_its_whole_module, tests))
    sizes = Counter(class_name(test) for test in set(tests) if not skips_its_whole_module(test))
    largest_first = sorted(sizes, key=lambda name: (-sizes[name], name))
    at_once = processes_at_once(os.environ, os.cpu_count())
    ran, skipped, failed = run_classes(largest_first, at_once)
    seconds = time.monotonic() - start
    print(f"\nRan {ran + skipped_modules} tests in {seconds:.1f}s, at most {at_once} at once")
    if failed:
        print(f"FAILED: {', '.join(failed)}")
        sys.exit(1)
    skipped += skipped_modules
    print(f"OK (skipped={skipped})" if skipped else "OK")


if __name__ == "__main__":
    main()
