import unittest

from document_ai.data_cleaner import normalize_transaction
from document_ai.duplicate_detector import find_possible_duplicates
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

    def test_normalization_does_not_invent_missing_values(self):
        result = normalize_transaction({"description": "Urea fertilizer", "amount": "1,250"})
        self.assertEqual(result["amount"], 1250.0)
        self.assertIsNone(result["transaction_date"])
        self.assertEqual(result["category"], "fertilizer")

    def test_validation_flags_missing_amount(self):
        result = validate_transaction({"description": "Fertilizer", "category": "fertilizer"})
        self.assertFalse(result["is_valid"])
        self.assertTrue(result["errors"])

    def test_duplicate_detection(self):
        tx = {"transaction_date": "2026-12-01", "supplier": "ABC", "amount": 1000, "description": "Urea"}
        self.assertEqual(find_possible_duplicates(tx, [tx]), [0])


if __name__ == "__main__":
    unittest.main()
