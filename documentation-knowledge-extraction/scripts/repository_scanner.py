#!/usr/bin/env python3
"""Extract repository inventory and deterministic Python structure as JSON."""

from __future__ import annotations

import argparse
import ast
import json
from pathlib import Path


EXCLUDED_DIRS = {
    ".git",
    ".venv",
    "venv",
    "__pycache__",
    "build",
    "dist",
    "node_modules",
    "site-packages",
}
MANIFEST_NAMES = {
    "pyproject.toml",
    "requirements.txt",
    "setup.py",
    "setup.cfg",
    "Pipfile",
}
DOCUMENTATION_NAMES = {
    "README",
    "README.md",
    "README.rst",
    "CONTRIBUTING.md",
    "CHANGELOG.md",
}
ENTRY_POINT_NAMES = {"__main__.py", "main.py", "app.py"}
TEST_DIR_NAMES = {"test", "tests"}


def _relative(path: Path, root: Path) -> str:
    return path.relative_to(root).as_posix()


def _is_excluded(path: Path, root: Path) -> bool:
    return any(part in EXCLUDED_DIRS for part in path.relative_to(root).parts[:-1])


def _function_record(node: ast.FunctionDef | ast.AsyncFunctionDef) -> dict:
    return {
        "name": node.name,
        "kind": "async_function" if isinstance(node, ast.AsyncFunctionDef) else "function",
        "line_start": node.lineno,
        "line_end": node.end_lineno,
        "docstring": ast.get_docstring(node),
    }


def _class_record(node: ast.ClassDef) -> dict:
    methods = [
        _function_record(child)
        for child in node.body
        if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef))
    ]
    return {
        "name": node.name,
        "kind": "class",
        "line_start": node.lineno,
        "line_end": node.end_lineno,
        "docstring": ast.get_docstring(node),
        "methods": methods,
    }


def _extract_python(path: Path, root: Path) -> dict:
    relative_path = _relative(path, root)
    source = path.read_text(encoding="utf-8")
    try:
        tree = ast.parse(source, filename=relative_path)
    except SyntaxError as error:
        return {
            "path": relative_path,
            "parse_error": {
                "message": error.msg,
                "line": error.lineno,
            },
        }

    imports = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imports.extend(
                {
                    "module": alias.name,
                    "names": [alias.name],
                    "line": node.lineno,
                }
                for alias in node.names
            )
        elif isinstance(node, ast.ImportFrom):
            imports.append(
                {
                    "module": node.module,
                    "level": node.level,
                    "names": [alias.name for alias in node.names],
                    "line": node.lineno,
                }
            )

    functions = [
        _function_record(node)
        for node in tree.body
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
    ]
    classes = [_class_record(node) for node in tree.body if isinstance(node, ast.ClassDef)]

    return {
        "path": relative_path,
        "line_start": 1,
        "line_end": len(source.splitlines()),
        "module_docstring": ast.get_docstring(tree),
        "imports": imports,
        "functions": functions,
        "classes": classes,
    }


def scan(root: Path) -> dict:
    """Return repository inventory and parsed Python structure; no code is executed."""
    root = root.resolve()
    if not root.is_dir():
        raise ValueError(f"Not a directory: {root}")

    files = sorted(
        (
            path
            for path in root.rglob("*")
            if path.is_file() and not _is_excluded(path, root)
        ),
        key=lambda path: path.as_posix().lower(),
    )
    python_files = [path for path in files if path.suffix == ".py"]
    manifests = [
        _relative(path, root)
        for path in files
        if path.name in MANIFEST_NAMES or path.name.startswith("requirements-")
    ]
    documentation = [
        _relative(path, root)
        for path in files
        if path.name in DOCUMENTATION_NAMES or "docs" in path.relative_to(root).parts
    ]
    tests = [
        _relative(path, root)
        for path in python_files
        if path.name.startswith("test_")
        or any(part.lower() in TEST_DIR_NAMES for part in path.relative_to(root).parts[:-1])
    ]
    entry_points = [
        _relative(path, root) for path in python_files if path.name in ENTRY_POINT_NAMES
    ]

    modules = []
    for path in python_files:
        try:
            modules.append(_extract_python(path, root))
        except (OSError, UnicodeError) as error:
            modules.append(
                {
                    "path": _relative(path, root),
                    "read_error": f"{type(error).__name__}: {error}",
                }
            )

    return {
        "repository": root.name,
        "root": str(root),
        "technology": {
            "primary_language": "Python" if python_files else "Unknown",
            "python_files": len(python_files),
        },
        "manifests": manifests,
        "documentation": documentation,
        "entry_points": entry_points,
        "tests": tests,
        "modules": modules,
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", nargs="?", default=".", help="Repository root")
    parser.add_argument("-o", "--output", help="Write JSON to this file")
    return parser


def main() -> int:
    args = build_parser().parse_args()
    try:
        result = scan(Path(args.root))
        rendered = json.dumps(result, indent=2)
        if args.output:
            Path(args.output).write_text(rendered + "\n", encoding="utf-8")
        else:
            print(rendered)
    except (OSError, ValueError) as error:
        raise SystemExit(str(error)) from error
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
