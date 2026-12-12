import unittest
from unittest.mock import patch

from document_ai.data_cleaner import normalize_transaction
from document_ai.document_processor import process_document
from document_ai.duplicate_detector import (
    document_fingerprint,
    find_possible_duplicates,
    transaction_fingerprint,
)
from document_ai.receipt_extractor import extract_receipt_fields
from document_ai.transaction_classifier import classify_transaction
from document_ai.validation import validate_transaction


class TestDocumentAI(unittest.TestCase):
    def test_expense_categories(self):
        self.assertEqual(classify_transaction("Urea fertilizer 2 bags"), "fertilizer")
        self.assertEqual(classify_transaction("Tractor rent"), "machinery")
        self.assertEqual(classify_transaction("Mazdoor payment"), "labour")

    def test_receipt_total_and_date(self):
        text = "ABC Agriculture Store\nDate: 12/11/2026\nUrea fertilizer 2 bags 14000\nGrand Total: Rs. 14000"
        result = extract_receipt_fields(text, "receipt.txt")
        self.assertEqual(result["transaction_date"], "2026-11-12")
        self.assertEqual(result["total_amount"], 14000.0)
        self.assertEqual(result["items"][0]["category"], "fertilizer")
        self.assertTrue(result["needs_review"])

    def test_no_explicit_total_is_not_guessed_from_largest_number(self):
        result = extract_receipt_fields("ABC Store\nUrea fertilizer 2 bags 14000")
        self.assertIsNone(result["total_amount"])
        self.assertEqual(result["items"][0]["amount"], 14000.0)

    def test_unclassified_line_item_is_preserved_for_review(self):
        result = extract_receipt_fields("ABC Store\nMiscellaneous farm supply 850")
        self.assertEqual(len(result["items"]), 1)
        self.assertEqual(result["items"][0]["category"], "other")

    def test_date_line_is_not_mistaken_for_an_item(self):
        result = extract_receipt_fields("ABC Store\nDate: 12/11/2026\nTotal: 1500")
        self.assertEqual(result["items"], [])

    def test_normalization_does_not_invent_missing_values(self):
        result = normalize_transaction({"description": "Urea fertilizer", "amount": "1,250"})
        self.assertEqual(result["amount"], 1250.0)
        self.assertIsNone(result["transaction_date"])
        self.assertEqual(result["category"], "fertilizer")

    def test_validation_flags_missing_amount(self):
        result = validate_transaction({"description": "Fertilizer", "category": "fertilizer"})
        self.assertFalse(result["is_valid"])
        self.assertTrue(result["errors"])

    def test_validation_rejects_invalid_amount_and_date(self):
        result = validate_transaction({
            "amount": "NaN",
            "transaction_date": "31/12/2026",
            "transaction_type": "expense",
        })
        self.assertFalse(result["is_valid"])
        self.assertGreaterEqual(len(result["errors"]), 2)

    def test_validation_checks_quantity(self):
        result = validate_transaction({"amount": 100, "quantity": 0, "transaction_type": "expense"})
        self.assertIn("Quantity must be greater than zero.", result["errors"])

    def test_duplicate_detection_normalizes_amount_format(self):
        tx = {"transaction_date": "2026-12-01", "supplier": "ABC", "amount": 1000, "description": "Urea"}
        same = {"transaction_date": "2026-12-01", "supplier": " abc ", "amount": "1,000.00", "description": "Urea"}
        self.assertEqual(find_possible_duplicates(tx, [same]), [0])

    def test_empty_records_are_not_marked_as_duplicates(self):
        self.assertEqual(transaction_fingerprint({}), "")
        self.assertEqual(find_possible_duplicates({}, [{}, {}]), [])
        self.assertEqual(document_fingerprint("   "), "")

    def test_pipeline_marks_results_as_unverified_and_flags_duplicates(self):
        existing = [{"transaction_date": "2026-11-12", "supplier": "ABC Agriculture Store",
                     "amount": 14000, "description": "Urea fertilizer 2 bags"}]
        with patch("document_ai.document_processor.extract_text", return_value={
            "text": "ABC Agriculture Store\nDate: 12/11/2026\nUrea fertilizer 2 bags 14000\nGrand Total: 14000",
            "method": "mock", "pages": 1,
        }):
            result = process_document("sample.pdf", existing_transactions=existing)
        self.assertEqual(result["status"], "needs_user_verification")
        self.assertFalse(result["can_save"])
        self.assertEqual(result["transactions"][0]["possible_duplicate_indexes"], [0])

    def test_pipeline_does_not_save_or_create_transactions_from_empty_text(self):
        with patch("document_ai.document_processor.extract_text", return_value={
            "text": "", "method": "mock", "pages": 1,
        }):
            result = process_document("blank.pdf")
        self.assertEqual(result["transactions"], [])
        self.assertFalse(result["can_save"])


if __name__ == "__main__":
    unittest.main()
