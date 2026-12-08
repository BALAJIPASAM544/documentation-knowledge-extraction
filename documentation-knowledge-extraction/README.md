# Documentation and Knowledge Extraction Skill

This project contains an Agent Skills-compatible skill for extracting repository knowledge and preparing evidence-based documentation. It includes Python source analysis, Markdown templates, validation scripts, and an illustrative output example.

The project does not execute source code from a repository being analyzed.

## Supported Capabilities

- Agent Skills-style `SKILL.md` instructions with a required `name` and `description`.
- Full or incremental repository analysis instructions.
- Python AST analysis of modules, imports, classes, methods, functions, arguments, annotations, nested entities, and source line ranges.
- Repository inventory through the existing Python scanner.
- Repository overview and module documentation templates.
- Structured JSON analysis output.
- Markdown evidence and uncertainty conventions.
- Repository Markdown validation.
- Detection and reporting of Python syntax errors and unreadable files.
- Exclusion of `.git`, virtual environments, `node_modules`, `build`, `dist`, and `__pycache__` directories.

Generated business logic documentation still requires an AI agent or reviewer to combine source evidence; this project does not implement a domain-analysis model.

## Requirements

- Python 3.10 or newer.
- No third-party Python packages are required for the analyzer or validator.

The analyzer uses the Python standard library:

- `ast`
- `argparse`
- `json`
- `pathlib`

## Installation

Clone or download this directory, then open a terminal at the project root:

```powershell
cd "C:\Users\bpasam\Documents\LLM engineering track\documentation-knowledge-extraction"
```

No package installation is required. Verify Python:

```powershell
python --version
```

## Analyze a Python Repository

Print AST analysis as JSON:

```powershell
python scripts/analyze_python.py C:\path\to\repository
```

Write the result to a file:

```powershell
python scripts/analyze_python.py C:\path\to\repository --output analysis.json
```

If no repository argument is supplied, the analyzer uses the current directory:

```powershell
python scripts/analyze_python.py
```

Display CLI help:

```powershell
python scripts/analyze_python.py --help
```

## Scan a Repository

The existing inventory scanner can print general repository metadata and Python module structure:

```powershell
python scripts/repository_scanner.py C:\path\to\repository
```

Write scanner JSON to a file:

```powershell
python scripts/repository_scanner.py C:\path\to\repository --output repository.json
```

## Validate Markdown Output

Validate a repository summary:

```powershell
python scripts/validate_output.py examples/sample-markdown-output.md --kind repository
```

Validate module documentation:

```powershell
python scripts/validate_output.py generated/module.md --kind module
```

The validator checks required headings and source-record formatting. It does not verify that factual claims match repository evidence.

## Output Format

### AST JSON

`scripts/analyze_python.py` produces a JSON object containing:

- repository name and resolved root path;
- excluded directory names;
- number of discovered Python files;
- one record per Python file.

Each file record contains:

- repository-relative path;
- first and last line numbers;
- module docstring;
- imports and import aliases;
- top-level classes and functions;
- nested functions and nested classes;
- method and function arguments;
- return annotations;
- decorators;
- function and class docstrings;
- syntax or read-error details.

Example:

```json
{
  "repository": "sample_repository",
  "root": "C:\\path\\to\\sample_repository",
  "ignored_directories": [".git", ".venv", "build", "dist", "node_modules"],
  "file_count": 1,
  "files": []
}
```

The `files` array is omitted by neither the implementation nor this example; a real run includes a file record for each discovered Python file.

Syntax errors use a record similar to:

```json
{
  "path": "broken.py",
  "error": {
    "type": "SyntaxError",
    "message": "invalid syntax",
    "line": 1,
    "column": 16
  }
}
```

Unreadable or undecodable files use an `error` record containing the Python exception type and message.

### Markdown

The repository summary follows [references/output-schema.md](references/output-schema.md) and [templates/repository-summary.md](templates/repository-summary.md).

The module document follows [templates/module-documentation.md](templates/module-documentation.md). Source records use repository-relative paths:

```markdown
- `relative/path/to/file.py` — evidence description
```

The [illustrative Markdown example](examples/sample-markdown-output.md) demonstrates repository summaries, module responsibilities, code entities, dependencies, business observations, evidence, and uncertainties. It is explicitly fictional and must not be interpreted as analysis of a real repository.

## Agent Skill Use

The main instructions are in [SKILL.md](SKILL.md). Compatible agents can load the skill metadata, activate the full instructions, and access bundled scripts and references as needed.

The project is designed to remain portable:

- It uses standard Python and Markdown.
- It does not import Google ADK, LangChain, or other agent frameworks.
- Scripts accept normal filesystem paths and print or write JSON.
- Markdown templates and schema files are plain text.
- The skill's workflow can be implemented by a different agent runtime without a framework-specific adapter.

An integration can call `scripts/analyze_python.py`, add repository source or manifest evidence, and ask the agent to generate the requested Markdown or JSON artifacts. The agent remains responsible for evidence classification and business interpretation; the scripts do not generate natural-language findings.

## Incremental Analysis

The skill instructions support selected-file or selected-module analysis. Incremental runs should include:

- the selected source files;
- directly relevant imports;
- nearby manifests or configuration;
- relevant tests;
- existing documentation when it affects scope or conflicts.

No dedicated incremental CLI flag is currently implemented. An integration can provide a filtered file list or metadata payload, or point the analyzer at a smaller repository directory.

## Tests

Run the unit test suite:

```powershell
python -m unittest discover -s tests -p "test_*.py" -v
```

The tests cover:

- module and class extraction;
- sync and async functions;
- function arguments and annotations;
- nested functions and nested classes;
- syntax errors;
- invalid UTF-8 files;
- virtual environment and generated directory exclusions;
- JSON serialization;
- source-code nonexecution.

## Known Limitations

- AST analysis is static. It does not establish runtime behavior, side effects, API availability, or business intent.
- Only Python source is parsed by `analyze_python.py`.
- Python source must use UTF-8 for successful reading.
- Nested classes and nested functions inside control-flow bodies are represented; more complex symbol relationships are not resolved.
- Imports are recorded syntactically; import resolution and external-package versions are not verified.
- The analyzer does not execute source code and cannot observe dynamic behavior.
- The repository scanner is Python-oriented for module extraction.
- Markdown validation verifies required structure, not claim accuracy or evidence correctness.
- No general natural-language documentation generator is included in the scripts.
- No dedicated incremental analyzer CLI or JSON documentation generation pipeline is implemented.
- The illustrative output is fictional and does not represent repository findings.
- Official `skills-ref` CLI validation was not available during implementation and is not claimed as a completed check.

## Future Enhancements

- Add dedicated incremental file and module CLI options.
- Add syntax support and extraction strategies for additional languages.
- Add stable source-link generation for Markdown output.
- Add dependency manifest parsing beyond the existing repository inventory.
- Add machine-readable extraction confidence and uncertainty fields.
- Add project-aware import resolution and call-site extraction.
- Add JSON Schema validation for generated documentation data.
- Add a framework-neutral documentation generation pipeline.
- Add support for `.gitignore` and custom exclusion patterns.
- Integrate an available official Agent Skills validator in a testable environment.

## Project Layout

```text
SKILL.md
README.md
scripts/
  analyze_python.py
  repository_scanner.py
  validate_output.py
references/
  documentation-standards.md
  extraction-guidelines.md
  output-schema.md
templates/
  module-documentation.md
  repository-summary.md
tests/
  test_analyze_python.py
  test_extractor.py
  test_skill_cases.md
  fixtures/
examples/
  sample-markdown-output.md
```
