# Test Cases

## Repository Scanner

1. Run against the current repository.
2. Confirm JSON includes only existing repository paths.
3. Confirm excluded directories do not appear in source or test lists.
4. Confirm a package manifest appears under `manifests`.
5. Confirm an invalid path produces a clear error.

## Repository Output Validation

1. Validate a complete repository summary.
2. Confirm a missing `Architecture` heading returns a failure.
3. Confirm the title is required.
4. Confirm an explicit `Unknown` gap is acceptable.

## Module Output Validation

1. Validate a complete module document.
2. Confirm a missing `Sources` section returns a failure.
3. Confirm a source record uses `- \`path\`` format.

## Extraction Quality

1. A claim about runtime behavior has source evidence.
2. An environment variable is traced to source or an example file.
3. A conflict between documentation and implementation is reported, not hidden.
4. A secret-like value is excluded from generated documentation.
