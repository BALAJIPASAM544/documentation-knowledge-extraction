#!/usr/bin/env python3
"""Analyze Python source files in a repository using Python's ast module."""

from __future__ import annotations

import argparse
import ast
import json
import sys
from pathlib import Path


IGNORED_DIRECTORY_NAMES = {
    ".git",
    ".venv",
    "venv",
    "env",
    "virtualenv",
    "node_modules",
    "build",
    "dist",
    "__pycache__",
}


def is_ignored_directory(directory: Path) -> bool:
    """Return whether a directory should be excluded from the scan."""
    name = directory.name.lower()
    return name in IGNORED_DIRECTORY_NAMES or "venv" in name


def find_python_files(root: Path) -> list[Path]:
    """Find Python files below root without traversing ignored directories."""
    files: list[Path] = []

    def visit(directory: Path) -> None:
        try:
            children = sorted(directory.iterdir(), key=lambda item: item.name.lower())
        except OSError:
            return

        for item in children:
            if item.is_dir():
                if not is_ignored_directory(item):
                    visit(item)
            elif item.is_file() and item.suffix.lower() == ".py":
                files.append(item)

    visit(root)
    return files


def annotation_text(annotation: ast.expr | None) -> str | None:
    """Convert an annotation AST to readable source text."""
    if annotation is None:
        return None
    try:
        return ast.unparse(annotation)
    except (AttributeError, ValueError):
        return ast.dump(annotation, include_attributes=False)


def argument_record(argument: ast.arg) -> dict:
    """Create a structured record for one function argument."""
    return {
        "name": argument.arg,
        "annotation": annotation_text(argument.annotation),
        "line": argument.lineno,
    }


def arguments_record(arguments: ast.arguments) -> dict:
    """Create a structured record for all function arguments."""
    positional_only = [argument_record(item) for item in arguments.posonlyargs]
    positional_or_keyword = [argument_record(item) for item in arguments.args]
    keyword_only = [argument_record(item) for item in arguments.kwonlyargs]

    positional_defaults = [
        ast.unparse(default)
        for default in arguments.defaults
    ]

    keyword_defaults = [
        ast.unparse(default) if default is not None else None
        for default in arguments.kw_defaults
    ]

    return {
        "positional_only": positional_only,
        "positional_or_keyword": positional_or_keyword,
        "vararg": argument_record(arguments.vararg) if arguments.vararg else None,
        "keyword_only": keyword_only,
        "kwarg": argument_record(arguments.kwarg) if arguments.kwarg else None,
        "positional_defaults": positional_defaults,
        "keyword_defaults": keyword_defaults,
    }


def find_nested_functions(body: list[ast.stmt]) -> list[ast.FunctionDef | ast.AsyncFunctionDef]:
    """Find nested functions without entering a nested function or class body."""
    found: list[ast.FunctionDef | ast.AsyncFunctionDef] = []

    def visit(node: ast.AST) -> None:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            found.append(node)
            return
        if isinstance(node, ast.ClassDef):
            return
        for child in ast.iter_child_nodes(node):
            visit(child)

    for statement in body:
        visit(statement)
    return found


def find_nested_classes(body: list[ast.stmt]) -> list[ast.ClassDef]:
    """Find classes directly nested in a function's control-flow body."""
    found: list[ast.ClassDef] = []

    def visit(node: ast.AST) -> None:
        if isinstance(node, ast.ClassDef):
            found.append(node)
            return
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            return
        for child in ast.iter_child_nodes(node):
            visit(child)

    for statement in body:
        visit(statement)
    return found


def function_record(node: ast.FunctionDef | ast.AsyncFunctionDef, kind: str) -> dict:
    """Create a structured record for a function or method."""
    nested_functions = [
        function_record(child, "nested_function")
        for child in find_nested_functions(node.body)
    ]

    nested_classes = [
        class_record(child)
        for child in find_nested_classes(node.body)
    ]

    return {
        "name": node.name,
        "kind": "async_method" if kind == "method" and isinstance(node, ast.AsyncFunctionDef) else
                "async_nested_function" if kind == "nested_function" and isinstance(node, ast.AsyncFunctionDef) else
                "async_function" if isinstance(node, ast.AsyncFunctionDef) else kind,
        "arguments": arguments_record(node.args),
        "return_annotation": annotation_text(node.returns),
        "line_start": node.lineno,
        "line_end": node.end_lineno,
        "decorators": [ast.unparse(item) for item in node.decorator_list],
        "docstring": ast.get_docstring(node),
        "nested_functions": nested_functions,
        "nested_classes": nested_classes,
    }


def class_record(node: ast.ClassDef) -> dict:
    """Create a structured record for a class and its direct members."""
    methods = [
        function_record(child, "method")
        for child in node.body
        if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef))
    ]
    nested_classes = [
        class_record(child)
        for child in node.body
        if isinstance(child, ast.ClassDef)
    ]

    return {
        "name": node.name,
        "kind": "class",
        "line_start": node.lineno,
        "line_end": node.end_lineno,
        "decorators": [ast.unparse(item) for item in node.decorator_list],
        "docstring": ast.get_docstring(node),
        "base_classes": [ast.unparse(base) for base in node.bases],
        "methods": methods,
        "nested_classes": nested_classes,
    }


def imports_record(tree: ast.Module) -> list[dict]:
    """Extract import statements with their source line numbers."""
    imports: list[dict] = []

    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imports.append({
                "kind": "import",
                "names": [alias.name for alias in node.names],
                "aliases": {alias.asname: alias.name for alias in node.names if alias.asname},
                "line": node.lineno,
            })
        elif isinstance(node, ast.ImportFrom):
            imports.append({
                "kind": "from_import",
                "module": node.module,
                "level": node.level,
                "names": [alias.name for alias in node.names],
                "aliases": {alias.asname: alias.name for alias in node.names if alias.asname},
                "line": node.lineno,
            })

    return sorted(imports, key=lambda item: item["line"])


def analyze_file(path: Path, root: Path) -> dict:
    """Analyze one file without executing it."""
    relative_path = path.relative_to(root).as_posix()

    try:
        source = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as error:
        return {
            "path": relative_path,
            "error": {
                "type": type(error).__name__,
                "message": str(error),
            },
        }

    try:
        tree = ast.parse(source, filename=relative_path)
    except SyntaxError as error:
        return {
            "path": relative_path,
            "error": {
                "type": "SyntaxError",
                "message": error.msg,
                "line": error.lineno,
                "column": error.offset,
            },
        }

    classes = [
        class_record(node)
        for node in tree.body
        if isinstance(node, ast.ClassDef)
    ]
    functions = [
        function_record(node, "function")
        for node in tree.body
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
    ]

    return {
        "path": relative_path,
        "line_start": 1,
        "line_end": len(source.splitlines()),
        "module_docstring": ast.get_docstring(tree),
        "imports": imports_record(tree),
        "classes": classes,
        "functions": functions,
    }


def analyze_repository(root: Path) -> dict:
    """Analyze all eligible Python files under a repository root."""
    root = root.resolve()
    if not root.exists():
        raise ValueError(f"Repository path does not exist: {root}")
    if not root.is_dir():
        raise ValueError(f"Repository path is not a directory: {root}")

    files = find_python_files(root)
    return {
        "repository": root.name,
        "root": str(root),
        "ignored_directories": sorted(IGNORED_DIRECTORY_NAMES),
        "file_count": len(files),
        "files": [analyze_file(path, root) for path in files],
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Analyze Python source with the built-in AST module. Source code is never executed.",
    )
    parser.add_argument("repository", nargs="?", default=".", help="Repository directory (default: current directory)")
    parser.add_argument("-o", "--output", help="Write JSON output to this file instead of standard output")
    return parser


def main() -> int:
    args = build_parser().parse_args()

    try:
        result = analyze_repository(Path(args.repository))
        rendered = json.dumps(result, indent=2, ensure_ascii=False)

        if args.output:
            output_path = Path(args.output)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            output_path.write_text(rendered + "\n", encoding="utf-8")
        else:
            print(rendered)
        return 0
    except (OSError, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
