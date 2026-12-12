"""End-to-end document processing pipeline for FairFarm AI."""
from __future__ import annotations

from pathlib import Path
from typing import Any

from .data_cleaner import normalize_transaction
from .duplicate_detector import document_fingerprint, find_possible_duplicates
from .ocr_engine import extract_text
from .receipt_extractor import extract_receipt_fields
from .validation import validate_transaction


def process_document(
    file_path: str | Path,
    *,
    farm_id: str | None = None,
    season: str | None = None,
    ocr_language: str = "eng",
    existing_transactions: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Return draft transactions for farmer review; this function never saves data."""
    path = Path(file_path)
    ocr = extract_text(path, language=ocr_language)
    receipt = extract_receipt_fields(ocr["text"], source_name=path.name)
    existing = existing_transactions or []

    transactions = []
    for item in receipt.get("items", []):
        transaction = normalize_transaction({
            **item,
            "transaction_date": receipt.get("transaction_date"),
            "supplier": receipt.get("supplier"),
            "transaction_type": "expense",
            "currency": receipt.get("currency", "PKR"),
            "farm_id": farm_id,
            "season": season,
            "source_document": path.name,
            "verification_status": "pending",
        })
        transactions.append({
            "data": transaction,
            "validation": validate_transaction(transaction),
            "possible_duplicate_indexes": find_possible_duplicates(transaction, existing),
        })

    total = receipt.get("total_amount")
    if not transactions and total is not None:
        transaction = normalize_transaction({
            "transaction_date": receipt.get("transaction_date"),
            "description": "Receipt total - item details not identified",
            "category": "other",
            "transaction_type": "expense",
            "amount": total,
            "currency": receipt.get("currency", "PKR"),
            "supplier": receipt.get("supplier"),
            "farm_id": farm_id,
            "season": season,
            "source_document": path.name,
            "verification_status": "pending",
        })
        transactions.append({
            "data": transaction,
            "validation": validate_transaction(transaction),
            "possible_duplicate_indexes": find_possible_duplicates(transaction, existing),
        })

    return {
        "source_document": path.name,
        "ocr_method": ocr["method"],
        "page_count": ocr["pages"],
        "raw_text": ocr["text"],
        "document_fingerprint": document_fingerprint(ocr["text"]),
        "receipt_summary": {
            "transaction_date": receipt.get("transaction_date"),
            "supplier": receipt.get("supplier"),
            "total_amount": total,
            "currency": receipt.get("currency", "PKR"),
            "needs_review": True,
            "extraction_notes": receipt.get("extraction_notes", []),
        },
        "transactions": transactions,
        "status": "needs_user_verification",
        "can_save": False,
    }
