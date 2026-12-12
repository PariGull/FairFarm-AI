"""Validation and review flags for extracted transactions."""
from __future__ import annotations

from datetime import date
from typing import Any


def validate_transaction(transaction: dict[str, Any]) -> dict[str, Any]:
    errors: list[str] = []
    warnings: list[str] = []

    amount = transaction.get("amount")
    if amount is None:
        errors.append("Amount is missing; enter it from the original receipt.")
    else:
        try:
            if float(amount) < 0:
                errors.append("Amount cannot be negative.")
        except (TypeError, ValueError):
            errors.append("Amount must be numeric.")

    tx_date = transaction.get("transaction_date")
    if tx_date:
        try:
            date.fromisoformat(str(tx_date))
        except ValueError:
            warnings.append("Date is not in YYYY-MM-DD format; verify it.")
    else:
        warnings.append("Transaction date was not detected.")

    if not transaction.get("description"):
        warnings.append("Description or item name is missing.")
    if not transaction.get("category") or transaction.get("category") == "other":
        warnings.append("Expense category is unknown; choose a category.")
    if not transaction.get("supplier"):
        warnings.append("Supplier was not identified.")

    return {
        "is_valid": len(errors) == 0,
        "errors": errors,
        "warnings": warnings,
        "verification_status": "needs_correction" if errors else "pending_review",
    }
