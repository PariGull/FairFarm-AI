"""Normalize extracted transaction data without inventing missing values."""
from __future__ import annotations

import re
from typing import Any

from .transaction_classifier import classify_transaction


def normalize_transaction(data: dict[str, Any]) -> dict[str, Any]:
    description = re.sub(r"\s+", " ", str(data.get("description") or "")).strip()
    category = str(data.get("category") or "").strip().lower()
    if not category or category == "other":
        category = classify_transaction(description)

    amount = data.get("amount")
    try:
        amount = round(float(str(amount).replace(",", "")), 2) if amount not in (None, "") else None
    except (TypeError, ValueError):
        amount = None

    quantity = data.get("quantity")
    try:
        quantity = float(quantity) if quantity not in (None, "") else None
    except (TypeError, ValueError):
        quantity = None

    return {
        "transaction_date": data.get("transaction_date") or None,
        "description": description or None,
        "category": category,
        "transaction_type": data.get("transaction_type") or "expense",
        "quantity": quantity,
        "unit": data.get("unit") or None,
        "unit_price": data.get("unit_price"),
        "amount": amount,
        "currency": data.get("currency") or "PKR",
        "supplier": data.get("supplier") or None,
        "farm_id": data.get("farm_id") or None,
        "season": data.get("season") or None,
        "verification_status": data.get("verification_status") or "pending",
        "source_document": data.get("source_document") or None,
    }
