import json
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))

from analyze_python import analyze_repository


class AnalyzePythonTests(unittest.TestCase):
    def test_extracts_functions_classes_methods_and_nested_functions(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            (root / "example.py").write_text(
                '"""Example module."""\n'
                "import json as json_alias\n"
                "from pathlib import Path\n"
                "def top(value: int, *items: str) -> bool:\n"
                "    def inner(label: str = 'x') -> str:\n"
                "        return label\n"
                "    return bool(items)\n"
                "class Reader:\n"
                "    async def read(self, path: Path) -> str:\n"
                "        return str(path)\n",
                encoding="utf-8",
            )

            result = analyze_repository(root)

        file_result = result["files"][0]
        self.assertEqual(file_result["module_docstring"], "Example module.")
        self.assertEqual(file_result["imports"][0]["aliases"], {"json_alias": "json"})

        function = file_result["functions"][0]
        self.assertEqual(function["name"], "top")
        self.assertEqual(function["kind"], "function")
        self.assertEqual(function["return_annotation"], "bool")
        self.assertEqual(function["arguments"]["vararg"]["name"], "items")
        self.assertEqual(function["nested_functions"][0]["name"], "inner")

        method = file_result["classes"][0]["methods"][0]
        self.assertEqual(method["kind"], "async_method")
        self.assertEqual(method["return_annotation"], "str")

    def test_records_syntax_errors_and_ignores_virtual_environments(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            (root / "broken.py").write_text("def unfinished(:\n", encoding="utf-8")
            (root / ".venv").mkdir()
            (root / ".venv" / "ignored.py").write_text("raise RuntimeError('no')\n", encoding="utf-8")

            result = analyze_repository(root)

        self.assertEqual(result["file_count"], 1)
        self.assertEqual(result["files"][0]["error"], {
            "type": "SyntaxError",
            "message": "invalid syntax",
            "line": 1,
            "column": 16,
        })

    def test_extracts_fixture_nested_entities_and_preserves_line_numbers(self):
        root = Path(__file__).resolve().parent / "fixtures" / "sample_repository"
        result = analyze_repository(root)

        file_result = result["files"][0]
        self.assertEqual(file_result["module_docstring"], "Illustrative account service module.")
        self.assertEqual(file_result["imports"][0]["line"], 3)
        self.assertEqual(file_result["imports"][1]["aliases"], {"bucket_map": "defaultdict"})

        account_service = file_result["classes"][0]
        balance_method = account_service["methods"][0]
        self.assertEqual(balance_method["line_start"], 10)
        self.assertEqual(balance_method["line_end"], 26)
        self.assertEqual(balance_method["nested_functions"][0]["name"], "format_balance")
        self.assertEqual(balance_method["nested_functions"][1]["name"], "nested_lookup")
        self.assertEqual(balance_method["nested_classes"][0]["name"], "LocalPolicy")
        self.assertEqual(balance_method["nested_classes"][0]["methods"][0]["name"], "permits")

        async_function = file_result["functions"][0]
        self.assertEqual(async_function["kind"], "async_function")
        self.assertEqual(async_function["arguments"]["positional_or_keyword"][0]["annotation"], "str")
        self.assertEqual(async_function["return_annotation"], "AccountService")

    def test_handles_invalid_utf8_and_ignored_directory_variants(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            (root / "invalid.py").write_bytes(b"\xff\xfe")
            for directory_name in (".git", "node_modules", "build", "dist", "virtualenv-custom"):
                directory = root / directory_name
                directory.mkdir()
                (directory / "ignored.py").write_text("raise RuntimeError('must not scan')\n", encoding="utf-8")

            result = analyze_repository(root)

        self.assertEqual(result["file_count"], 1)
        self.assertEqual(result["files"][0]["path"], "invalid.py")
        self.assertEqual(result["files"][0]["error"]["type"], "UnicodeDecodeError")

    def test_result_is_json_serializable_and_never_executes_source(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            marker = root / "executed.txt"
            (root / "side_effect.py").write_text(
                "from pathlib import Path\n"
                f"Path({str(marker)!r}).write_text('executed')\n",
                encoding="utf-8",
            )

            result = analyze_repository(root)
            rendered = json.dumps(result)

        self.assertIn("side_effect.py", rendered)
        self.assertFalse(marker.exists())


if __name__ == "__main__":
    unittest.main()
