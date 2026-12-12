# FairFarm AI — Member 1: Document Intelligence

This module converts farmer receipts and invoices into structured, reviewable transaction records.

## Responsibilities covered

- Read text-based PDF receipts.
- OCR image receipts (JPG, PNG, TIFF, BMP, WEBP).
- OCR scanned PDFs when the optional PDF rendering dependencies are installed.
- Extract likely date, supplier, total and line-item descriptions.
- Classify common farm expenses.
- Normalize transaction records.
- Flag missing or inconsistent values.
- Detect possible duplicate records without deleting anything.
- Optionally use an LLM to interpret ambiguous text.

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
```

For Urdu text, pass an installed Tesseract language code such as `urd` (the Urdu trained data must be installed): `process_document(path, ocr_language="eng+urd")`.

## Optional LLM helper

Set `OPENAI_API_KEY` and optionally `FAIRFARM_LLM_MODEL`. Then call `interpret_receipt_text(raw_text)` from `document_ai.llm_processor`. The LLM is optional; the OCR and rule-based pipeline can run without an API key.

## Important data-quality rule

OCR output is a draft, not confirmed financial data. The pipeline always marks the document for user review. The farmer must verify and correct the extracted values before the records are used for profit/loss analysis. This module does not decide whether a purchase was wasteful; Member 2's financial engine performs that analysis using verified records and relevant farm context.

## Tests

```powershell
python -m unittest discover -s tests -v
```

## Output contract

Each transaction follows the shared FairFarm data structure: transaction_date, description, category, transaction_type, quantity, unit, unit_price, amount, currency, supplier, farm_id, season, verification_status, and source_document.
