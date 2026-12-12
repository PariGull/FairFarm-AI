"""Optional LLM-assisted normalization for ambiguous receipt text.

The core application works without an LLM key. To enable this optional helper,
set OPENAI_API_KEY and optionally FAIRFARM_LLM_MODEL. The function returns
structured suggestions only; users must verify them before saving.
"""
from __future__ import annotations

import json
import os
from typing import Any


def interpret_receipt_text(raw_text: str) -> dict[str, Any] | None:
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key or not raw_text.strip():
        return None
    try:
        from openai import OpenAI
        client = OpenAI(api_key=api_key)
        model = os.getenv("FAIRFARM_LLM_MODEL", "gpt-4.1-mini")
        response = client.chat.completions.create(
            model=model,
            temperature=0,
            response_format={"type": "json_object"},
            messages=[
                {
                    "role": "system",
                    "content": (
                        "Extract receipt facts into JSON. Do not guess missing values. "
                        "Use null when unknown. Return keys transaction_date (YYYY-MM-DD or null), "
                        "supplier, currency, total_amount, and items (array of description, category, "
                        "quantity, unit, unit_price, amount). Categories may be seeds, fertilizer, "
                        "pesticides, labour, machinery, irrigation, transportation, contractor_payments, "
                        "land_rent, equipment_repair, crop_sales, or other. Include a notes array."
                    ),
                },
                {"role": "user", "content": raw_text[:12000]},
            ],
        )
        result = json.loads(response.choices[0].message.content or "{}")
        result["needs_review"] = True
        return result
    except Exception:
        # OCR/rule-based extraction remains available if the optional LLM fails.
        return None
