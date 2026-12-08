# Documentation Standards

## Style

- Write concise, present-tense prose.
- Use repository names, path names, and public symbols exactly as defined.
- Define acronyms at first use.
- Prefer tables for stable inventories and lists for workflows.
- Keep narrative summaries to a few paragraphs.
- Separate setup instructions from runtime behavior.

## Terminology

Use consistent terms:

- **Repository**: the complete source tree being documented.
- **Module**: a cohesive source package, subsystem, or independently documented directory.
- **Entry point**: code that starts or exposes a user-facing or integration-facing workflow.
- **Public API**: a symbol or interface intended for use outside the defining module.
- **Dependency**: an externally declared package or service required by the repository.

## Markdown

- Start each generated document with a clear title.
- Use descriptive headings, not generic labels.
- Use repository-relative Markdown links for existing files.
- Include fenced language identifiers on code blocks.
- Do not embed secrets or environment values from source files.

## Review Checklist

- Every architecture claim has evidence.
- Every command is present in repository configuration or scripts.
- Every environment variable is traceable to source or an example file.
- No secret value appears in the output.
- Unknown areas are explicit.
- Relative links resolve from the generated document location.
