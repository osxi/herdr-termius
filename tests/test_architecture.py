"""Guards for ADR-0001: standard library only, and imports that respect the layers."""

import ast
import subprocess
import sys
import unittest
from pathlib import Path

PACKAGE = "herdr_termius"
ROOT = Path(__file__).resolve().parent.parent / PACKAGE

ALLOWED_IMPORTS = {
    "__init__": set(),
    "log": set(),
    "status": set(),
    "osc7501": {"status"},
    "herdr": {"log", "status", "osc7501"},
    "clients": {"log", "status", "osc7501"},
    "writer": {"log", "status", "osc7501", "herdr", "clients"},
    "main": {"log", "status", "osc7501", "herdr", "clients", "writer"},
    "attach": {"log", "status", "osc7501", "herdr", "clients", "writer", "main"},
}

STANDARD_ONLY_AFTER_39 = {"tomllib"}


def imported_modules(source):
    """Return the absolute dotted names a module imports; relative imports are resolved."""
    names = set()
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Import):
            names.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            base = node.module or ""
            if node.level:
                base = f"{PACKAGE}.{base}" if base else PACKAGE
            if base == PACKAGE:
                names.update(f"{PACKAGE}.{alias.name}" for alias in node.names)
            else:
                names.add(base)
    return names


class ArchitectureTest(unittest.TestCase):
    def modules(self):
        return {path.stem: path.read_text(encoding="utf-8") for path in ROOT.glob("*.py")}

    def test_every_layer_exists_and_no_unlisted_module(self):
        self.assertEqual(set(self.modules()), set(ALLOWED_IMPORTS))

    def test_layers_import_only_from_the_layers_above(self):
        for name, source in self.modules().items():
            own = {n.split(".")[1] for n in imported_modules(source) if n.startswith(PACKAGE + ".")}
            self.assertLessEqual(own, ALLOWED_IMPORTS[name], f"{name} breaks the layer order")

    @unittest.skipUnless(hasattr(sys, "stdlib_module_names"), "needs Python 3.10 to list the names")
    def test_only_the_python_39_standard_library(self):
        allowed = (set(sys.stdlib_module_names) - STANDARD_ONLY_AFTER_39) | {PACKAGE}
        for name, source in self.modules().items():
            roots = {n.split(".")[0] for n in imported_modules(source)}
            self.assertEqual(roots - allowed, set(), f"{name} imports a third-party module")

    def test_starting_does_not_load_what_only_trouble_or_macos_needs(self):
        for name, slow in (("main", {"logging", "shutil"}), ("attach", {"logging"})):
            code = f"import sys, {PACKAGE}.{name}; print(*sys.modules)"
            loaded = subprocess.check_output([sys.executable, "-c", code], cwd=ROOT.parent)
            self.assertEqual(slow & set(loaded.decode().split()), set(), name)


if __name__ == "__main__":
    unittest.main()
