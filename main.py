"""Compare manually captured visible labels at baseline and enlarged text."""
import argparse
import json
import sys
from pathlib import Path


def unique_pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate key: {key}")
        result[key] = value
    return result


def reject_constant(value):
    raise ValueError(f"Invalid JSON constant: {value}")


def normalize(label):
    return " ".join(label.split())


def state(expected, visible):
    if visible is None:
        return "missing_evidence"
    actual = normalize(visible)
    if not actual:
        return "not_visible"
    if actual == expected:
        return "match"
    for marker in ("…", "..."):
        if actual.endswith(marker):
            prefix = actual[:-len(marker)].rstrip()
            if prefix and expected.startswith(prefix) and prefix != expected:
                return "truncated"
    return "different"


def receipt(rows):
    if not isinstance(rows, list) or not rows:
        raise ValueError("Expected a nonempty list of observations")
    identities = set()
    results = []
    keys = {"screen", "control", "intended", "baseline", "large"}
    for i, row in enumerate(rows):
        if not isinstance(row, dict) or row.keys() != keys:
            raise ValueError(f"Invalid fields in row {i}")
        for k in ("screen", "control", "intended"):
            if not isinstance(row[k], str) or not normalize(row[k]):
                raise ValueError(f"{k} must be nonempty text in row {i}")
        for k in ("baseline", "large"):
            if row[k] is not None and not isinstance(row[k], str):
                raise ValueError(f"{k} must be text or null in row {i}")
        screen, control, expected = (normalize(row[k]) for k in ("screen", "control", "intended"))
        key = (screen, control)
        if key in identities:
            raise ValueError(f"Duplicate screen/control in row {i}")
        identities.add(key)
        baseline, large = (state(expected, row[k]) for k in ("baseline", "large"))
        if baseline == large == "match":
            verdict = "READY"
        elif "missing_evidence" in (baseline, large):
            verdict = "NEEDS_EVIDENCE"
        elif baseline == "match":
            verdict = "LARGE_TEXT_REGRESSION"
        else:
            verdict = "BASELINE_ISSUE"
        results.append(dict(screen=screen, control=control, intended=expected,
                            baseline_visible=row["baseline"], large_visible=row["large"],
                            baseline=baseline, large=large, verdict=verdict))
    count = sum(r["verdict"] == "READY" for r in results)
    return dict(status="READY" if count == len(results) else "HOLD",
                ready=count, held=len(results)-count, observations=results)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("fixture", type=Path)
    args = parser.parse_args()
    try:
        raw = args.fixture.read_text(encoding="utf-8")
        report = receipt(json.loads(raw, object_pairs_hook=unique_pairs,
                                    parse_constant=reject_constant))
    except (OSError, ValueError, RecursionError) as exc:
        print(f"Invalid fixture: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(report, indent=2, ensure_ascii=True))
    return int(report["status"] == "HOLD")


if __name__ == "__main__":
    sys.exit(main())
