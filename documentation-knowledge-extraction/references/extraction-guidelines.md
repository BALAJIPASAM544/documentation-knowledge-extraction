# Extraction Guidelines

## Discovery Order

1. Locate build and package manifests.
2. Locate readme, documentation, and contribution files.
3. Locate entry points and application startup code.
4. Locate routing, public exports, configuration, and database definitions.
5. Locate tests because they document intended behavior and edge cases.
6. Locate module-specific implementation files.

Common discovery files include:

- `package.json`, `pyproject.toml`, `Cargo.toml`, `go.mod`, `pom.xml`, `*.sln`, `*.csproj`
- `README*`, `CONTRIBUTING*`, `docs/**`, `CHANGELOG*`
- `src/index.*`, `src/main.*`, `app/**`, `cmd/**`, `lib/**`
- `Dockerfile*`, `compose*.yml`, `.env.example`, CI workflow files

## Classification

Use these labels consistently:

- **Fact**: directly extracted from source, syntax structure, or configuration. Include a path and line reference where available.
- **Interpretation**: an explanation of likely intent or business logic that is not explicit in syntax. State the supporting evidence and do not present it as a fact.
- **Unknown**: no source evidence was found.
- **Recommendation**: a proposed improvement, not a current behavior.

Do not present recommendations as implementation facts.

The scanner uses Python's abstract syntax tree (AST). Its structural output is factual, but it cannot establish runtime behavior, side effects, or business intent. Do not infer those solely from a function or variable name.

## Evidence

Link every extracted module or public API to repository-relative source paths. Include symbol names and line ranges when available. If line numbers are unstable, use the file and symbol name.

For generated summaries:

- Cite at least one source for architecture claims.
- Cite configuration files for environment and runtime requirements.
- Cite tests for behavioral guarantees.
- Cite manifests for dependencies and scripts.

## Scope Limits

Stop and report:

- If no repository root can be identified.
- If required generated artifacts are unspecified.
- If source files are inaccessible or encrypted.
- If the repository contains conflicting documentation and implementation.

In these cases, document the conflict rather than silently choosing an implementation.
