import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))

from repository_scanner import scan


class ScannerTests(unittest.TestCase):
    def test_extracts_python_structure_and_evidence_locations(self):
        fixture = Path(__file__).parent / "fixtures" / "sample_module.py"
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            (root / "sample_module.py").write_text(fixture.read_text(encoding="utf-8"), encoding="utf-8")

            result = scan(root)

        self.assertEqual(result["technology"]["primary_language"], "Python")
        self.assertEqual(len(result["modules"]), 1)
        module = result["modules"][0]
        self.assertEqual(module["path"], "sample_module.py")
        self.assertEqual(module["module_docstring"], "Small fixture for deterministic Python structure extraction.")
        self.assertEqual(
            {item["module"] for item in module["imports"]},
            {"pathlib", "json"},
        )
        self.assertEqual(module["functions"][0]["name"], "parse_document")
        self.assertGreater(module["functions"][0]["line_end"], module["functions"][0]["line_start"])
        reader = module["classes"][0]
        self.assertEqual(reader["name"], "Reader")
        self.assertEqual([method["name"] for method in reader["methods"]], ["read", "read_async"])
        self.assertEqual(reader["methods"][1]["kind"], "async_function")

    def test_records_syntax_errors_without_discarding_repository(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            (root / "broken.py").write_text("def unfinished(:\n", encoding="utf-8")

            result = scan(root)

        self.assertEqual(result["technology"]["primary_language"], "Python")
        self.assertEqual(result["modules"][0]["path"], "broken.py")
        self.assertIn("parse_error", result["modules"][0])

    def test_excludes_generated_and_virtual_environment_directories(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            for directory in (".git", ".venv", "__pycache__", "build", "dist"):
                excluded = root / directory
                excluded.mkdir()
                (excluded / "hidden.py").write_text("secret = True\n", encoding="utf-8")
            (root / "visible.py").write_text("visible = True\n", encoding="utf-8")

            result = scan(root)

        self.assertEqual([module["path"] for module in result["modules"]], ["visible.py"])

    def test_rejects_missing_repository_root(self):
        with self.assertRaisesRegex(ValueError, "Not a directory"):
            scan(Path("missing-repository-root"))


if __name__ == "__main__":
    unittest.main()
