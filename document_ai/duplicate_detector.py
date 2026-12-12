"""Flag likely duplicate receipts/transactions; never delete automatically."""
from __future__ import annotations

import hashlib
import re
from typing import Any


def document_fingerprint(raw_text: str) -> str:
    normalized = re.sub(r"\s+", " ", (raw_text or "").lower()).strip()
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()


def transaction_fingerprint(transaction: dict[str, Any]) -> str:
    parts = [
        str(transaction.get("transaction_date") or "").strip().lower(),
        str(transaction.get("supplier") or "").strip().lower(),
        str(transaction.get("amount") or "").strip().lower(),
        str(transaction.get("description") or "").strip().lower(),
    ]
    return hashlib.sha256("|".join(parts).encode("utf-8")).hexdigest()


def find_possible_duplicates(transaction: dict[str, Any], existing: list[dict[str, Any]]) -> list[int]:
    """Return indexes of existing records with the same normalized key."""
    key = transaction_fingerprint(transaction)
    return [i for i, item in enumerate(existing) if transaction_fingerprint(item) == key]
