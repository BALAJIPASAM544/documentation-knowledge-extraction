"""Illustrative account service module."""

import json
from collections import defaultdict as bucket_map


class AccountService:
    """Provide account operations."""

    def get_balance(self, account_id: str) -> int | None:
        """Return an account balance when present."""
        def format_balance(value: int) -> str:
            return f"{value}"

        if account_id:
            def nested_lookup(value: str) -> str:
                return value

            class LocalPolicy:
                """Document a nested policy type."""

                def permits(self, enabled: bool = True) -> bool:
                    return enabled

            _ = (format_balance, nested_lookup, LocalPolicy)
        return None


async def load_service(name: str = "default") -> AccountService:
    """Load the illustrative service."""
    return AccountService()
