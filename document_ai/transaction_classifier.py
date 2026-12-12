"""Rule-based classification of farming purchases and income descriptions."""
from __future__ import annotations

import re

CATEGORY_KEYWORDS = {
    "seeds": ("seed", "seeds", "بیج", "بجائی"),
    "fertilizer": ("fertilizer", "urea", "dap", "npk", "potash", "سونا یوریا", "کھاد"),
    "pesticides": ("pesticide", "insecticide", "herbicide", "fungicide", "spray", "زرعی زہر", "سپرے"),
    "labour": ("labour", "labor", "worker", "mazdoor", "مزدور", "اجرت"),
    "machinery": ("tractor", "harvester", "machinery", "machine rent", "ٹریکٹر", "مشینری"),
    "irrigation": ("irrigation", "water", "tubewell", "diesel for pump", "پانی", "ٹیوب ویل"),
    "transportation": ("transport", "freight", "delivery", "truck", "ب کرایہ", "ٹرانسپورٹ"),
    "contractor_payments": ("contractor", "thekedar", "ٹھیکیدار"),
    "land_rent": ("land rent", "lease rent", "ٹھیکہ زمین", "زمین کا کرایہ"),
    "equipment_repair": ("repair", "maintenance", "spare parts", "مرمت"),
    "crop_sales": ("crop sale", "wheat sale", "cotton sale", "mango sale", "فصل فروخت", "گندم فروخت"),
}


def classify_transaction(description: str) -> str:
    """Return a category label, or 'other' when no rule matches."""
    value = re.sub(r"\s+", " ", (description or "").lower()).strip()
    for category, keywords in CATEGORY_KEYWORDS.items():
        if any(keyword in value for keyword in keywords):
            return category
    return "other"
