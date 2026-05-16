# Autonomous Insurance Claims Processing Agent

A lightweight Python project that reads FNOL documents, extracts key claim fields, checks for missing data, and recommends a routing decision.

## What it does

- Supports `.pdf` and `.txt` FNOL files
- Extracts policy, incident, involved party, asset, and claim fields
- Detects missing mandatory fields
- Applies routing rules:
  - Missing mandatory field(s) → `Manual review`
  - Description contains `fraud`, `inconsistent`, or `staged` → `Investigation Flag`
  - Claim type is `injury` → `Specialist Queue`
  - Estimated damage < 25000 → `Fast-track`
  - Otherwise → `Standard Review`
- Exports JSON in the required format

## Files

- `main.py` – command-line entry point
- `extractor.py` – text extraction and field extraction
- `router.py` – routing logic
- `requirements.txt` – dependencies
- `sample_docs/sample_fnol.txt` – sample FNOL input
- `sample_output.json` – example output

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Run

Process a single file:

```bash
python main.py sample_docs/sample_fnol.txt
```

Process a folder:

```bash
python main.py sample_docs/
```

Save output to a custom file:

```bash
python main.py sample_docs/sample_fnol.txt -o result.json
```

## Notes

- Field extraction is based on label patterns and can be improved with OCR or an LLM if the PDF layout is inconsistent.
- If you receive scanned PDFs, add OCR such as `pytesseract` as a next step.

## Additional sample FNOL files

- `sample_docs/sample_fnol_manual_review.txt` → triggers `Manual review`
- `sample_docs/sample_fnol_specialist_queue.txt` → triggers `Specialist Queue`
