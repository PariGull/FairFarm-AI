"""Extract reviewable receipt fields with conservative, editable heuristics."""
from __future__ import annotations

import re
from datetime import datetime
from typing import Any

from .transaction_classifier import classify_transaction

NUMBER_RE = re.compile(r"(?<![\w/.-])(?:PKR\s*|Rs\.?\s*|Rupees\s*)?([0-9][0-9,]*(?:\.\d{1,2})?)(?![\w/.-])", re.I)
DATE_RE = re.compile(r"\b(\d{4}[/-]\d{1,2}[/-]\d{1,2}|\d{1,2}[/-]\d{1,2}[/-]\d{2,4})\b")
TOTAL_RE = re.compile(r"^\s*(?:grand\s+total|net\s+total|total\s+amount|total|amount\s+due|payable|کل\s*رقم|ٹوٹل)\b", re.I)
DATE_LABEL_RE = re.compile(r"^\s*(?:date|dated|invoice\s*date|bill\s*date)\b", re.I)
SUPPLIER_WORDS = ("supplier", "vendor", "seller", "shop", "store", "dealer")


def _parse_date(text: str) -> str | None:
    match = DATE_RE.search(text or "")
    if not match:
        return None
    raw = match.group(1)
    formats = ("%Y-%m-%d", "%Y/%m/%d", "%d/%m/%Y", "%d-%m-%Y", "%d/%m/%y", "%d-%m-%y")
    for fmt in formats:
        try:
            return datetime.strptime(raw, fmt).date().isoformat()
        except ValueError:
            continue
    return None


def _money_values(text: str) -> list[float]:
    values: list[float] = []
    for match in NUMBER_RE.finditer(text or ""):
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
    # The first line is only a tentative supplier candidate; the UI must ask for confirmation.
    return lines[0][:120] if lines else None


def extract_receipt_fields(text: str, source_name: str = "") -> dict[str, Any]:
    """Extract likely fields. Never infer a grand total from the largest number."""
    lines = [line.strip() for line in (text or "").splitlines() if line.strip()]
    full_text = "\n".join(lines)
    date = _parse_date(full_text)

    total = None
    for line in lines:
        if TOTAL_RE.search(line):
            values = _money_values(line)
            if values:
                total = values[-1]

    items: list[dict[str, Any]] = []
    for line in lines:
        if TOTAL_RE.search(line) or DATE_LABEL_RE.search(line):
            continue
        values = _money_values(line)
        if not values:
            continue
        description = NUMBER_RE.sub("", line).strip(" :-|")
        if not description:
            continue
        category = classify_transaction(description)
        amount = values[-1]
        quantity = values[0] if len(values) > 1 else None
        items.append({
            "description": description[:160],
            "category": category,
            "quantity": quantity,
            "unit": None,
            "unit_price": values[-1] if len(values) > 2 else None,
            "amount": amount,
            "confidence": "low" if category == "other" or len(values) > 1 else "medium",
            "source_line": line[:240],
        })

    notes = [
        "OCR and extracted fields are estimates; verify every value against the original document.",
        "Dates with an ambiguous day/month order are interpreted using day/month/year, as commonly used in Pakistan.",
        "A total is returned only when an explicit total label is detected; otherwise it remains unknown.",
        "Line-item amounts and quantities are heuristic candidates and require farmer confirmation.",
    ]
    if not lines:
        notes.append("No readable text was extracted from this document.")
    if total is None:
        notes.append("No explicit grand total was detected.")

    return {
        "source_name": source_name,
        "transaction_date": date,
        "supplier": _supplier(lines),
        "currency": "PKR",
        "total_amount": total,
        "items": items,
        "raw_text": full_text,
        "needs_review": True,
        "extraction_notes": notes,
    }
