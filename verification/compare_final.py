"""Compare a formal summary against Claude's matching reference JSON.

Integer counts, grid endpoints, case IDs and archive hashes must match exactly.
Continuous estimates must agree when displayed to two decimal places.
"""
import argparse
import json
from math import isfinite
from pathlib import Path


def compare(reference, actual, *, allow_settings_change=False):
    mismatches, skipped = [], []
    checked = 0

    def visit(path, expected, found):
        nonlocal checked
        label = "/".join(map(str, path))
        if path == ("settings_sha256",) and allow_settings_change:
            if not isinstance(found, str) or len(found) != 64:
                mismatches.append("Invalid settings digest in formal summary")
            skipped.append(f"{label}: {expected} -> {found}")
            return
        if isinstance(expected, dict):
            if not isinstance(found, dict):
                mismatches.append(f"{label}: expected an object")
                return
            for k, value in expected.items():
                if path == ("ties",) and k.startswith(("ties|minus_minilm|", "ties|hybrid_minus|")):
                    skipped.append(f"{label}/{k}: pending approval")
                    if k in found:
                        mismatches.append(f"{label}/{k}: unapproved comparison present in official output")
                elif k not in found:
                    mismatches.append(f"{label}/{k}: missing")
                else:
                    visit((*path, k), value, found[k])
        elif isinstance(expected, list):
            if not isinstance(found, list) or len(found) != len(expected):
                mismatches.append(f"{label}: expected a list of length {len(expected)}")
                return
            for i, (a, b) in enumerate(zip(expected, found)):
                visit((*path, i), a, b)
        else:
            checked += 1
            if isinstance(expected, float):
                same = (type(found) in (int, float) and isfinite(found)
                        and f"{expected:.2f}" == f"{found:.2f}")
            else:
                same = expected == found and type(expected) is type(found)
            if not same:
                mismatches.append(f"{label}: reference={expected!r}, actual={found!r}")

    visit((), reference, actual)
    return {"checked_leaves": checked, "skipped": skipped, "mismatches": mismatches}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reference", type=Path, required=True)
    parser.add_argument("--actual", type=Path, required=True)
    parser.add_argument("--allow-settings-change", action="store_true",
                        help="For the historical rehearsal only: record both config digests.")
    args = parser.parse_args()
    reference = json.loads(args.reference.read_text(encoding="utf-8"))
    actual = json.loads(args.actual.read_text(encoding="utf-8"))
    report = compare(reference, actual, allow_settings_change=args.allow_settings_change)
    print(json.dumps(report, indent=2))
    if report["mismatches"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
