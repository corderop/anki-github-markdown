#!/usr/bin/env python3
"""Vendor the addon's runtime dependencies into the markdown-it-py converter.

Anki can't install Python packages, so the addon ships its dependencies inside
`LIB_DIR`, a package of its own. The exact versions pinned in `uv.lock` (the
`vendor` dependency group) are installed there, and their imports are rewritten
to be relative, so the addon always runs its own copy and never one installed
by Anki or another addon.

The folder isn't committed. This script is run automatically by the tests and by
`development.sh`, and does nothing if the folder is already up to date.

Usage: python scripts/vendor.py [--force]
"""

import ast
import hashlib
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LIB_DIR = ROOT / "src" / "markdown" / "converter" / "markdown_it_py" / "lib"
STAMP_FILE = LIB_DIR / ".vendored"
# Oldest Python bundled with the Anki versions the addon supports.
PYTHON_VERSION = "3.9"
# Unused modules that import code by name at runtime and can't be rewritten.
EXCLUDED = [".lock", "bin", "pygments/sphinxext.py"]


def export_requirements() -> str:
    return subprocess.run(
        ["uv", "export", "--frozen", "--only-group", "vendor", "--no-hashes"]
        + ["--no-emit-project", "--no-header"],
        cwd=ROOT,
        check=True,
        capture_output=True,
        text=True,
    ).stdout


def stamp(requirements: str) -> str:
    """Identify a vendored folder by its requirements and the script that made it."""
    script_hash = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    return f"# vendor.py {script_hash}\n{requirements}"


def install(requirements: str, target: Path) -> None:
    subprocess.run(
        ["uv", "pip", "install", "--quiet", "--no-deps", "--python-version"]
        + [PYTHON_VERSION, "--target", str(target), "--requirements", "-"],
        cwd=ROOT,
        check=True,
        input=requirements,
        text=True,
    )
    for excluded in EXCLUDED:
        path = target / excluded
        if path.is_dir():
            shutil.rmtree(path)
        else:
            path.unlink(missing_ok=True)


def top_level_names(lib: Path) -> set:
    return {
        path.stem
        for path in lib.iterdir()
        if (path / "__init__.py").exists() or path.suffix == ".py"
    }


def alias(name: ast.alias) -> str:
    return f"{name.name} as {name.asname}" if name.asname else name.name


def rewrite_import(node: ast.Import, dots: str, names: set) -> str:
    statements = []
    for name in node.names:
        top, _, _ = name.name.partition(".")
        parent, _, leaf = name.name.rpartition(".")
        if top not in names:
            statements.append(f"import {alias(name)}")
        elif name.asname:  # import a.b as c -> from ..a import b as c
            statements.append(f"from {dots}{parent} import {leaf} as {name.asname}")
        else:  # import a.b -> binds `a` and loads `a.b`
            statements.append(f"from {dots} import {top}")
            if parent:
                statements.append(f"from {dots}{parent} import {leaf} as _{leaf}")
    return "; ".join(statements)


def rewrite_module(path: Path, lib: Path, names: set) -> None:
    """Make the imports of a vendored module relative to `lib`."""
    source = path.read_bytes()
    tree = ast.parse(source, filename=str(path))

    package_depth = len(path.parent.relative_to(lib).parts)
    dots = "." * (package_depth + 1)
    module_depth = package_depth + (path.name != "__init__.py")

    edits = []  # (node, new source)
    for node in ast.walk(tree):
        if (
            isinstance(node, ast.ImportFrom)
            and node.level == 0
            and node.module.partition(".")[0] in names
        ):
            imported = ", ".join(alias(name) for name in node.names)
            edits.append((node, f"from {dots}{node.module} import {imported}"))
        elif isinstance(node, ast.Import) and any(
            name.name.partition(".")[0] in names for name in node.names
        ):
            edits.append((node, rewrite_import(node, dots, names)))
        elif (
            isinstance(node, ast.Call)
            and isinstance(node.func, ast.Name)
            and node.func.id == "__import__"
        ):
            # Dynamic imports by absolute name, e.g. pygments loading its lexers.
            module = node.args[0]
            name = ast.get_source_segment(source.decode("utf-8"), module)
            prefix = f'__name__.rsplit(".", {module_depth})[0] + "."'
            edits.append((module, f"({prefix} + {name})"))

    if not edits:
        return

    line_offsets = [0]
    for line in source.splitlines(keepends=True):
        line_offsets.append(line_offsets[-1] + len(line))

    # AST offsets are in bytes. Apply edits from the end so offsets stay valid.
    for node, new_source in sorted(
        edits, key=lambda edit: (edit[0].lineno, edit[0].col_offset), reverse=True
    ):
        start = line_offsets[node.lineno - 1] + node.col_offset
        end = line_offsets[node.end_lineno - 1] + node.end_col_offset
        source = source[:start] + new_source.encode("utf-8") + source[end:]

    path.write_bytes(source)
    check_module(path, names)


def check_module(path: Path, names: set) -> None:
    for node in ast.walk(ast.parse(path.read_bytes(), filename=str(path))):
        absolute = (isinstance(node, ast.ImportFrom) and node.level == 0) and [
            node.module
        ]
        absolute = absolute or (
            isinstance(node, ast.Import) and [n.name for n in node.names]
        )
        for module in absolute or []:
            if module.partition(".")[0] in names:
                raise RuntimeError(f"{path}:{node.lineno}: absolute import of {module}")


def vendor(force: bool = False) -> None:
    requirements = export_requirements()
    expected_stamp = stamp(requirements)
    if not force and STAMP_FILE.exists() and STAMP_FILE.read_text() == expected_stamp:
        return

    print(f"Vendoring dependencies into {LIB_DIR.relative_to(ROOT)}...")
    # Build next to the final folder and swap it in, so a failure never leaves
    # a half-vendored folder behind.
    build_dir = LIB_DIR.with_name(LIB_DIR.name + ".tmp")
    shutil.rmtree(build_dir, ignore_errors=True)
    install(requirements, build_dir)

    names = top_level_names(build_dir)
    for path in build_dir.rglob("*.py"):
        rewrite_module(path, build_dir, names)

    (build_dir / "__init__.py").write_text(
        '"""Vendored dependencies, generated by scripts/vendor.py. Do not edit."""\n'
    )
    (build_dir / STAMP_FILE.name).write_text(expected_stamp)

    shutil.rmtree(LIB_DIR, ignore_errors=True)
    build_dir.rename(LIB_DIR)


if __name__ == "__main__":
    vendor(force="--force" in sys.argv[1:])
