# Runtime Architecture

The diagram shows the documented skill workflow. The agent host and natural-language documentation synthesis are external to this repository; the repository provides the instructions, Python utilities, references, and templates.

```mermaid
flowchart LR
    user["User / requester"]

    subgraph HOST["External agent host boundary"]
        host["Agent / skill host"]
        synthesis["Documentation synthesis<br/>agent capability"]
    end

    subgraph INPUT["Untrusted input boundary"]
        source["Target repository<br/>source and project files"]
    end

    subgraph LOCAL["Local skill package and tool boundary"]
        skill["Skill workflow<br/>SKILL.md"]
        cli["Python CLI entrypoints<br/>analyze_python.py (primary)<br/>repository_scanner.py (inventory)"]
        discovery["File discovery<br/>and directory exclusions"]
        ast["AST parsing and<br/>structural extraction"]
        json["JSON serialization<br/>and output"]
        validator["Markdown structure<br/>validator"]
        refs["Templates, output schema,<br/>and extraction guidance"]
        artifacts["JSON analysis and<br/>Markdown documentation"]
    end

    runtime["Python 3.10+<br/>standard library"]
    io["Local filesystem<br/>and stdout/stderr"]

    user --> host --> skill --> cli --> discovery --> ast --> json --> synthesis --> validator --> artifacts
    source --> discovery
    refs --> synthesis
    runtime -. "runtime dependency" .-> cli
    io -. "read input / write output" .-> cli
    io -. "read document / report result" .-> validator
```

## Primary path

1. The agent host loads the skill workflow and invokes the Python analyzer on a repository.
2. The analyzer discovers Python files, skips configured directories, parses source into abstract syntax trees (ASTs), and emits JSON. It does not execute the analyzed source.
3. The agent uses that analysis with the repository's documentation references and templates to produce documentation.
4. The Markdown validator checks required document structure; it does not verify claims against source evidence.

`repository_scanner.py` is a separate inventory-oriented CLI. It can report manifests, documentation, tests, entry points, and Python structure, but it is not the primary path shown above.

## External dependencies and trust boundaries

- **External runtime:** Python 3.10 or newer and its standard library. The repository declares no third-party runtime dependency for its analyzer or validator.
- **External integration:** An agent host orchestrates the skill and documentation synthesis. The host implementation and process-launch mechanism are not defined in this repository.
- **Input boundary:** The target repository is treated as data. Python source is parsed statically and never executed by the analyzer.
- **Output boundary:** Analysis and generated documentation are written to local files or standard output; the validator reports structural errors to standard error.
- **Network services:** None are required or declared by the documented workflow.

## Evidence

- [`README.md`](./README.md) — runtime requirements, commands, workflow, and capabilities.
- [`SKILL.md`](./SKILL.md) — analysis and documentation workflow.
- [`scripts/analyze_python.py`](./scripts/analyze_python.py) — source discovery, exclusions, AST analysis, and JSON output.
- [`scripts/repository_scanner.py`](./scripts/repository_scanner.py) — repository inventory and Python structure output.
- [`scripts/validate_output.py`](./scripts/validate_output.py) — Markdown heading and source-record checks.
- [`references/output-schema.md`](./references/output-schema.md) and [`templates/`](./templates/) — documentation structure and templates.
- [`tests/test_analyze_python.py`](./tests/test_analyze_python.py) — verifies analysis is JSON-serializable and does not execute source.
