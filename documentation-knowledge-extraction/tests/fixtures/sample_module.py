"""Small fixture for deterministic Python structure extraction."""

from pathlib import Path
import json as json_module


class Reader:
    """Reads a path."""

    def read(self, path: Path) -> str:
        """Return the file contents."""
        return path.read_text(encoding="utf-8")

    async def read_async(self, path: Path) -> str:
        return path.read_text(encoding="utf-8")


def parse_document(text: str) -> dict:
    """Parse a JSON document."""
    return json_module.loads(text)
