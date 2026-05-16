import re
from pathlib import Path
from typing import Dict, List, Tuple, Optional

try:
    import pdfplumber
except ImportError:  # pragma: no cover
    pdfplumber = None


FIELD_PATTERNS = {
    "Policy Number": [
        r"(?:policy\s*(?:number|no\.?|#)\s*[:\-]?\s*)([A-Z0-9\-\/]+)",
        r"(?:policy\s*#\s*[:\-]?\s*)([A-Z0-9\-\/]+)",
    ],
    "Policyholder Name": [
        r"(?:policyholder\s*name\s*[:\-]?\s*)([^\n\r]+)",
        r"(?:insured\s*name\s*[:\-]?\s*)([^\n\r]+)",
        r"(?:name\s*of\s*insured\s*[:\-]?\s*)([^\n\r]+)",
    ],
    "Effective Dates": [
        r"(?:effective\s*dates?\s*[:\-]?\s*)([^\n\r]+)",
        r"(?:policy\s*period\s*[:\-]?\s*)([^\n\r]+)",
    ],
    "Date": [
        r"(?:incident\s*date\s*[:\-]?\s*)([^\n\r]+)",
        r"(?:date\s*of\s*incident\s*[:\-]?\s*)([^\n\r]+)",
        r"(?:date\s*[:\-]?\s*)(\d{1,2}[\/\-]\d{1,2}[\/\-]\d{2,4})",
    ],
    "Time": [
        r"(?:incident\s*time\s*[:\-]?\s*)([^\n\r]+)",
        r"(?:time\s*of\s*incident\s*[:\-]?\s*)([^\n\r]+)",
        r"(?:time\s*[:\-]?\s*)(\d{1,2}:\d{2}(?:\s*[APMapm]{2})?)",
    ],
    "Location": [
        r"(?:location\s*[:\-]?\s*)([^\n\r]+)",
        r"(?:place\s*of\s*loss\s*[:\-]?\s*)([^\n\r]+)",
        r"(?:incident\s*location\s*[:\-]?\s*)([^\n\r]+)",
    ],
    "Description": [
        r"(?:description\s*[:\-]?\s*)([^\n\r]+)",
        r"(?:incident\s*description\s*[:\-]?\s*)([^\n\r]+)",
        r"(?:loss\s*description\s*[:\-]?\s*)([^\n\r]+)",
    ],
    "Claimant": [
        r"(?:claimant\s*[:\-]?\s*)([^\n\r]+)",
        r"(?:reported\s*by\s*[:\-]?\s*)([^\n\r]+)",
    ],
    "Third Parties": [
        r"(?:third\s*part(?:y|ies)\s*[:\-]?\s*)([^\n\r]+)",
        r"(?:involved\s*third\s*part(?:y|ies)\s*[:\-]?\s*)([^\n\r]+)",
    ],
    "Contact Details": [
        r"(?:contact\s*details?\s*[:\-]?\s*)([^\n\r]+)",
        r"(?:phone\s*[:\-]?\s*)([^\n\r]+)",
        r"(?:mobile\s*[:\-]?\s*)([^\n\r]+)",
        r"(?:email\s*[:\-]?\s*)([^\n\r]+)",
    ],
    "Asset Type": [
        r"(?:asset\s*type\s*[:\-]?\s*)([^\n\r]+)",
        r"(?:vehicle\s*type\s*[:\-]?\s*)([^\n\r]+)",
        r"(?:property\s*type\s*[:\-]?\s*)([^\n\r]+)",
    ],
    "Asset ID": [
        r"(?:asset\s*id\s*[:\-]?\s*)([^\n\r]+)",
        r"(?:vehicle\s*id\s*[:\-]?\s*)([^\n\r]+)",
        r"(?:registration\s*no\.?\s*[:\-]?\s*)([^\n\r]+)",
    ],
    "Estimated Damage": [
        r"(?:estimated\s*damage\s*[:\-]?\s*₹?\s*([\d,]+(?:\.\d{1,2})?))",
        r"(?:damage\s*estimate\s*[:\-]?\s*₹?\s*([\d,]+(?:\.\d{1,2})?))",
        r"(?:loss\s*estimate\s*[:\-]?\s*₹?\s*([\d,]+(?:\.\d{1,2})?))",
    ],
    "Claim Type": [
        r"(?:claim\s*type\s*[:\-]?\s*)([^\n\r]+)",
        r"(?:type\s*of\s*claim\s*[:\-]?\s*)([^\n\r]+)",
    ],
    "Attachments": [
        r"(?:attachments?\s*[:\-]?\s*)([^\n\r]+)",
        r"(?:enclosures?\s*[:\-]?\s*)([^\n\r]+)",
    ],
    "Initial Estimate": [
        r"(?:initial\s*estimate\s*[:\-]?\s*₹?\s*([\d,]+(?:\.\d{1,2})?))",
        r"(?:estimated\s*initial\s*value\s*[:\-]?\s*₹?\s*([\d,]+(?:\.\d{1,2})?))",
    ],
}

MANDATORY_FIELDS = [
    "Policy Number",
    "Policyholder Name",
    "Effective Dates",
    "Date",
    "Time",
    "Location",
    "Description",
    "Claimant",
    "Third Parties",
    "Contact Details",
    "Asset Type",
    "Asset ID",
    "Estimated Damage",
    "Claim Type",
    "Attachments",
    "Initial Estimate",
]


def _clean_value(value: str) -> str:
    value = value.strip()
    value = re.sub(r"\s+", " ", value)
    value = value.rstrip(".,;")
    return value


def _first_match(text: str, patterns: List[str]) -> Optional[str]:
    for pattern in patterns:
        m = re.search(pattern, text, flags=re.IGNORECASE)
        if m:
            return _clean_value(m.group(1))
    return None


def extract_text_from_file(file_path: str) -> str:
    path = Path(file_path)
    suffix = path.suffix.lower()

    if suffix == ".txt":
        return path.read_text(encoding="utf-8", errors="ignore")

    if suffix == ".pdf":
        if pdfplumber is None:
            raise ImportError("pdfplumber is required to read PDF files. Install dependencies first.")
        text_parts = []
        with pdfplumber.open(str(path)) as pdf:
            for page in pdf.pages:
                text_parts.append(page.extract_text() or "")
        return "\n".join(text_parts)

    raise ValueError(f"Unsupported file type: {suffix}. Use PDF or TXT.")


def extract_fields_from_text(text: str) -> Dict[str, object]:
    fields: Dict[str, object] = {}

    for field_name, patterns in FIELD_PATTERNS.items():
        value = _first_match(text, patterns)
        if value is not None:
            if field_name in {"Estimated Damage", "Initial Estimate"}:
                numeric = re.sub(r"[^\d.]", "", value)
                try:
                    fields[field_name] = float(numeric) if "." in numeric else int(numeric)
                except ValueError:
                    fields[field_name] = value
            else:
                fields[field_name] = value

    return fields


def find_missing_fields(fields: Dict[str, object]) -> List[str]:
    return [field for field in MANDATORY_FIELDS if field not in fields or fields[field] in ("", None)]


def detect_inconsistencies(text: str, fields: Dict[str, object]) -> List[str]:
    issues: List[str] = []
    lowered = text.lower()

    if "effective dates" in fields:
        raw = str(fields["Effective Dates"])
        date_matches = re.findall(r"(\d{1,2}[\/\-]\d{1,2}[\/\-]\d{2,4})", raw)
        if len(date_matches) >= 2:
            # Very lightweight check: compare lexically only when same format isn't guaranteed.
            pass

    if "estimated damage" in lowered and "initial estimate" in lowered:
        try:
            est = float(fields.get("Estimated Damage", 0))
            init = float(fields.get("Initial Estimate", 0))
            if init > 0 and est < 0:
                issues.append("Estimated damage is negative.")
        except Exception:
            pass

    return issues
