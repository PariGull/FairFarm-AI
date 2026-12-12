"""Validation and review flags for extracted transactions."""
from __future__ import annotations

from datetime import date
from decimal import Decimal, InvalidOperation
from typing import Any


def validate_transaction(transaction: dict[str, Any]) -> dict[str, Any]:
    errors: list[str] = []
    warnings: list[str] = []

    amount = transaction.get("amount")
    if amount in (None, ""):
        errors.append("Amount is missing; enter it from the original receipt.")
    else:
        try:
            numeric_amount = Decimal(str(amount).replace(",", ""))
            if not numeric_amount.is_finite():
                errors.append("Amount must be a finite number.")
            elif numeric_amount < 0:
                errors.append("Amount cannot be negative.")
        except (InvalidOperation, ValueError):
            errors.append("Amount must be numeric.")

    tx_date = transaction.get("transaction_date")
    if tx_date:
        try:
            parsed_date = date.fromisoformat(str(tx_date))
            if parsed_date > date.today():
                warnings.append("Transaction date is in the future; verify it.")
        except ValueError:
            errors.append("Date must use the YYYY-MM-DD format.")
    else:
        warnings.append("Transaction date was not detected.")

    if not transaction.get("description"):
        warnings.append("Description or item name is missing.")
    if not transaction.get("category") or transaction.get("category") == "other":
        warnings.append("Expense category is unknown; choose a category.")
    if not transaction.get("supplier"):
        warnings.append("Supplier was not identified.")

    transaction_type = transaction.get("transaction_type", "expense")
    if transaction_type not in {"expense", "income"}:
        errors.append("Transaction type must be 'expense' or 'income'.")

    quantity = transaction.get("quantity")
    if quantity not in (None, ""):
        try:
            if Decimal(str(quantity)) <= 0:
                errors.append("Quantity must be greater than zero.")
        except (InvalidOperation, ValueError):
            errors.append("Quantity must be numeric.")

    currency = transaction.get("currency")
    if currency and (not isinstance(currency, str) or len(currency.strip()) != 3):
        warnings.append("Currency should be a three-letter code such as PKR.")

    return {
        "is_valid": len(errors) == 0,
        "errors": errors,
        "warnings": warnings,
        "verification_status": "needs_correction" if errors else "pending_review",
    }
