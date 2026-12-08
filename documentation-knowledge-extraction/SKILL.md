---
name: documentation-knowledge-extraction
description: "Extract structured repository knowledge and generate documentation. Use when analyzing a codebase, summarizing modules, discovering APIs or architecture, or producing repository-summary and module-documentation artifacts."
compatibility: "Requires Python 3.10+ to run the bundled repository scanner and output validator."
metadata:
  author: "repository-maintainers"
  version: "1.0"
---

# Documentation Knowledge Extraction

Extract factual, traceable knowledge from a repository and convert it into Markdown and structured JSON. Do not claim runtime behavior, business intent, or external integrations that source evidence does not establish.

## When to Use

Invoke this skill for repository onboarding, architecture summaries, module guides, API inventories, dependency analysis, documentation updates, migration preparation, or code-to-knowledge extraction.

Accept a repository path, a list of selected files or modules, or extracted repository metadata containing source paths and content. If no scope is supplied, ask for a repository path or make the repository root explicit.

## Scope

- Analyze the full repository unless the user requests selected files or modules.
- For incremental analysis, process only the requested paths and their directly relevant imports, manifests, tests, and source references.
- Preserve existing documentation for unrelated parts of the repository.
- Produce Markdown and JSON only when requested, or when the output contract requires both.

## Workflow

1. Confirm the repository root and requested scope. Treat relative paths as repository-relative.
2. Prefer `scripts/analyze_python.py` for Python repositories. Run it against the root or supplied repository path; it uses AST parsing and never executes source code:
   ```text
   python scripts/analyze_python.py <repository-path>
   python scripts/analyze_python.py <repository-path> --output <analysis.json>
   ```
   If it is unavailable, use `scripts/repository_scanner.py` or inspect source files directly.
3. Inventory manifests, README and existing documentation, entry points, public APIs, configuration, tests, and dependencies. Use `references/extraction-guidelines.md` for discovery and evidence rules.
4. Build four evidence-backed views:
   - **Repository overview**: purpose, technology, architecture, entry points, configuration, workflows, testing, and known gaps.
   - **Module documentation**: purpose, location, public API, dependencies, behavior, configuration, testing, and sources.
   - **Code entity descriptions**: explain classes, functions, methods, arguments, return types, line ranges, and nested entities using the extracted structure.
   - **Dependency and business logic summaries**: report imports and declared dependencies separately from inferred domain behavior.
5. Generate repository and module Markdown with `templates/repository-summary.md` and `templates/module-documentation.md`. Use the required headings and source record format from `references/output-schema.md`.
6. Generate structured JSON only for machine-readable output. Follow the JSON shape in `references/output-schema.md`, but may add evidence-bearing fields such as `sources`, `line_start`, `line_end`, and `uncertainties`.
7. Validate Markdown with `scripts/validate_output.py`. Manually verify unresolved source references and JSON values against repository evidence.

## Evidence and Classification

- **Fact**: directly shown by source, AST output, configuration, manifest, or test. Cite a repository-relative path and line or symbol when available.
- **Interpretation**: plausible intent or likely business meaning. Label it `Interpretation` and cite the supporting source.
- **Unknown**: evidence is missing or conflicting. State the specific information that could not be established.
- **Recommendation**: a proposed change. Never present it as current behavior.

Every factual claim needs at least one source reference. For generated summaries, cite architecture in source, configuration in files, behavior in implementation or tests, and dependencies in manifests. Do not infer behavior solely from names or comments.

## Output Rules

- Use concise, present-tense Markdown.
- Preserve exact repository names, commands, symbols, environment variables, and package names.
- Separate source evidence from interpretation and unknowns.
- Report conflicts between documentation and implementation rather than silently choosing one.
- Do not include secrets or execute repository code.
- Omit unsupported sections only if they are not applicable; otherwise use `Unknown`.

## Resource Map

- [Extraction guidelines](references/extraction-guidelines.md)
- [Output schema](references/output-schema.md)
- [Python analyzer](scripts/analyze_python.py)
- [Repository scanner](scripts/repository_scanner.py)
- [Output validator](scripts/validate_output.py)
- [Repository summary template](templates/repository-summary.md)
- [Module documentation template](templates/module-documentation.md)
