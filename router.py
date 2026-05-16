from typing import Dict, List, Tuple
import re


INVESTIGATION_KEYWORDS = ("fraud", "inconsistent", "staged")


def _has_investigation_signal(description: str) -> bool:
    text = description.lower()

    if re.search(r"\b(no|not|without|absence of)\s+fraud\b", text):
        return False
    if re.search(r"\bfraud\s+indicators?\s+(?:noted|detected|seen|found)\b", text) and re.search(r"\bno\b", text):
        return False

    for keyword in INVESTIGATION_KEYWORDS:
        if re.search(rf"\b{re.escape(keyword)}\b", text):
            return True
    return False


def choose_route(fields: Dict[str, object], missing_fields: List[str]) -> Tuple[str, str]:
    if missing_fields:
        return "Manual review", "One or more mandatory fields are missing."

    description = str(fields.get("Description", ""))
    claim_type = str(fields.get("Claim Type", "")).lower()
    estimated_damage = fields.get("Estimated Damage")

    if _has_investigation_signal(description):
        return "Investigation Flag", "Description contains a fraud-related keyword."
    if claim_type == "injury":
        return "Specialist Queue", "Claim type is injury, so specialist handling is required."

    try:
        if estimated_damage is not None and float(estimated_damage) < 25000:
            return "Fast-track", "Estimated damage is below the ₹25,000 threshold."
    except (TypeError, ValueError):
        pass

    return "Standard Review", "No special routing rule was triggered."
