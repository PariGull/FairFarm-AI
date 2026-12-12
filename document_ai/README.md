# FairFarm AI — Document Intelligence

This module converts farmer receipts and invoices into structured, reviewable transaction drafts. It supports English and installed Tesseract language packs.

## Capabilities

- Read text-based PDF receipts and invoices.
- OCR image receipts (JPG, PNG, TIFF, BMP, WEBP).
- OCR scanned PDFs when the optional PDF rendering dependencies are installed.
- Extract tentative dates, supplier names, totals, and line items.
- Classify common farm expenses while preserving unknown categories for review.
- Normalize transaction records and validate amounts, dates, quantities, and types.
- Flag possible duplicate transactions without deleting or merging records.
- Optionally use an LLM to interpret ambiguous receipt text.

## Setup (Windows PowerShell)

From the repository root:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

For image OCR, install the Tesseract OCR application separately and ensure its executable is on PATH. Install the language data required by your receipts. For scanned PDFs, install Poppler as required by pdf2image.

## Quick use

```python
from document_ai import process_document

result = process_document(
    "sample_data/receipts/fertilizer_bill.jpg",
    farm_id="FARM-001",
    season="2026",
)

print(result["receipt_summary"])
for row in result["transactions"]:
    print(row["data"])
    print(row["validation"])
    print(row["possible_duplicate_indexes"])
```

To compare extracted transactions with existing records, pass them as `existing_transactions=[...]`. Duplicate matches are suggestions only; the application must ask the farmer before merging or discarding anything.

For Urdu text, pass an installed Tesseract language code such as `urd` (the Urdu trained data must be installed): `process_document(path, ocr_language="eng+urd")`.

## Optional LLM helper

Set `OPENAI_API_KEY` and optionally `FAIRFARM_LLM_MODEL`. Then call `interpret_receipt_text(raw_text)` from `document_ai.llm_processor`. The LLM is optional; OCR and rule-based processing do not require an API key.

## Data-quality and financial safeguards

OCR output is a draft, not confirmed financial data. Every result is marked for user review, and the pipeline does not save records to a database. Missing totals remain unknown: the largest number on a receipt is never assumed to be the grand total. Unclassified line items are retained for correction rather than dropped.

A high expense is not automatically a financial loss. This module does not decide whether a purchase was wasteful; financial analysis must use verified transactions and relevant farm context. Actual profit calculations also require sales/revenue records.

## Tests

Run from the repository root:

```powershell
python -m unittest discover -s tests -v
```

## Output contract

Each transaction follows the shared FairFarm data structure: transaction_date, description, category, transaction_type, quantity, unit, unit_price, amount, currency, supplier, farm_id, season, verification_status, and source_document.
