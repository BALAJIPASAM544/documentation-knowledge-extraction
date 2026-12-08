# Output Schema

Generated documentation must use this structure.

## Repository Summary

Required fields:

```markdown
# Repository Summary

## Overview

## Technology

## Architecture

## Entry Points

## Configuration

## Dependencies

## Workflows

## Testing

## Known Gaps

## Sources
```

Each field should contain meaningful content or an explicit `Unknown` statement.

## Module Documentation

Required fields:

```markdown
# <Module Name>

## Purpose

## Location

## Public API

## Dependencies

## Behavior

## Configuration

## Testing

## Sources
```

## Source Records

Source records should use this format:

```markdown
- `relative/path/to/file.ext` — <brief evidence description>
```

## Data Types

Do not emit unvalidated JSON as final documentation unless a machine-readable artifact was requested.

When JSON is requested, use:

```json
{
  "repository": "repository-name",
  "summary": "short factual summary",
  "modules": [
    {
      "name": "module-name",
      "purpose": "factual purpose",
      "sources": ["relative/path/to/file.ext"]
    }
  ],
  "gaps": ["explicit unknown or conflict"]
}
```
