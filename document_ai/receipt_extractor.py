"""Extract common receipt fields using transparent, editable heuristics."""
from __future__ import annotations

import re
from datetime import datetime
from typing import Any

from .transaction_classifier import classify_transaction

AMOUNT_RE = re.compile(r"(?<!\w)(?:PKR|Rs\.?|Rupees)?\s*([0-9][0-9,]*(?:\.\d{1,2})?)(?!\w)", re.I)
DATE_PATTERNS = [
    re.compile(r"\b(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})\b"),
    re.compile(r"\b(\d{4}[/-]\d{1,2}[/-]\d{1,2})\b"),
]
TOTAL_WORDS = ("grand total", "net total", "total", "amount due", "payable", "کل رقم", "ٹوٹل")
SUPPLIER_WORDS = ("supplier", "vendor", "seller", "shop", "store", "dealer")


def _parse_date(text: str) -> str | None:
    for pattern in DATE_PATTERNS:
        match = pattern.search(text)
        if not match:
            continue
        raw = match.group(1)
        for fmt in ("%d/%m/%Y", "%d-%m-%Y", "%d/%m/%y", "%d-%m-%y",
                    "%Y-%m-%d", "%Y/%m/%d", "%m/%d/%Y", "%m-%d-%Y"):
            try:
                return datetime.strptime(raw, fmt).date().isoformat()
            except ValueError:
                pass
    return None


def _money_values(text: str) -> list[float]:
    values = []
    for match in AMOUNT_RE.finditer(text):
        try:
            value = float(match.group(1).replace(",", ""))
            if value >= 0:
                values.append(value)
        except ValueError:
            continue
    return values


def _supplier(lines: list[str]) -> str | None:
    for line in lines[:8]:
        lower = line.lower()
        if any(word in lower for word in SUPPLIER_WORDS):
            cleaned = re.sub(r"(?i)\b(supplier|vendor|seller|shop|store|dealer)\b\s*:?\s*", "", line).strip()
            if cleaned:
                return cleaned[:120]
    # A receipt often starts with the shop name; treat this only as a low-confidence guess.
    return lines[0][:120] if lines else None


def extract_receipt_fields(text: str, source_name: str = "") -> dict[str, Any]:
    """Extract likely receipt data. All heuristic fields must be user-verified."""
    lines = [line.strip() for line in (text or "").splitlines() if line.strip()]
    full_text = "\n".join(lines)
    date = _parse_date(full_text)

    total = None
    for line in lines:
        if any(word in line.lower() for word in TOTAL_WORDS):
            values = _money_values(line)
            if values:
                total = values[-1]
    all_amounts = _money_values(full_text)
    if total is None and all_amounts:
        total = max(all_amounts)

    # Conservative line-item candidates: description followed by one or more numeric values.
    items = []
    for line in lines:
        values = _money_values(line)
        if not values:
            continue
        description = AMOUNT_RE.sub("", line).strip(" :-|")
        if not description or any(word in description.lower() for word in TOTAL_WORDS):
            continue
        category = classify_transaction(description)
        if category != "other":
            items.append({
                "description": description[:160],
                "category": category,
                "quantity": None,
                "unit": None,
                "unit_price": values[-1] if len(values) > 1 else None,
                "amount": values[-1],
                "confidence": "low",
            })

    return {
        "source_name": source_name,
        "transaction_date": date,
        "supplier": _supplier(lines),
        "currency": "PKR",
        "total_amount": total,
        "items": items,
        "raw_text": full_text,
        "needs_review": True,
        "extraction_notes": [
            "OCR and field extraction are estimates; verify every value against the original document.",
            "If no explicit total is found, the largest detected amount is used only as a tentative total."
        ],
    }
