import argparse
import json
from pathlib import Path
from typing import Any, Dict, List

from extractor import extract_text_from_file, extract_fields_from_text, find_missing_fields, detect_inconsistencies
from router import choose_route


def build_result(file_path: str) -> Dict[str, Any]:
    text = extract_text_from_file(file_path)
    fields = extract_fields_from_text(text)
    missing = find_missing_fields(fields)
    route, route_reason = choose_route(fields, missing)
    inconsistencies = detect_inconsistencies(text, fields)

    reasoning_parts = []
    if missing:
        reasoning_parts.append(f"Missing mandatory fields: {', '.join(missing)}.")
    if inconsistencies:
        reasoning_parts.append(f"Inconsistencies detected: {', '.join(inconsistencies)}.")
    reasoning_parts.append(route_reason)

    return {
        "extractedFields": fields,
        "missingFields": missing,
        "recommendedRoute": route,
        "reasoning": " ".join(reasoning_parts),
    }


def process_paths(paths: List[str]) -> List[Dict[str, Any]]:
    results = []
    for p in paths:
        results.append({
            "file": p,
            "result": build_result(p),
        })
    return results


def main() -> None:
    parser = argparse.ArgumentParser(description="Autonomous Insurance Claims Processing Agent")
    parser.add_argument(
        "input",
        nargs="+",
        help="One or more PDF/TXT FNOL documents, or a folder containing them.",
    )
    parser.add_argument(
        "-o",
        "--output",
        default="output.json",
        help="Output JSON file path (default: output.json)",
    )
    args = parser.parse_args()

    paths: List[str] = []
    for item in args.input:
        p = Path(item)
        if p.is_dir():
            for ext in ("*.pdf", "*.txt"):
                paths.extend(str(x) for x in sorted(p.glob(ext)))
        elif p.is_file():
            paths.append(str(p))
        else:
            raise FileNotFoundError(f"Path not found: {item}")

    if not paths:
        raise SystemExit("No PDF/TXT files found.")

    results = process_paths(paths)

    out_path = Path(args.output)
    out_path.write_text(json.dumps(results if len(results) > 1 else results[0]["result"], indent=2), encoding="utf-8")
    print(f"Saved result to {out_path.resolve()}")


if __name__ == "__main__":
    main()
