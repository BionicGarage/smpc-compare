"""Stage 4: measure how good the comparison is, using the gold standard.

Usage:  python -m smpc_compare.evaluate PRODUCT
"""

import json
from pathlib import Path

from smpc_compare.products import read_product

GOLD_DIR = Path("data/gold")


def countable(findings: list) -> list:
    """Return the findings that count: already rated and not a duplicate."""
    result = []
    for finding in findings:
        if finding["correct"] is not None and finding["duplicate_of"] is None:
            result.append(finding)
    return result


def precision(findings: list) -> float:
    """Return the share of findings that are real differences (0.0 to 1.0)."""
    correct = 0
    for finding in findings:
        if finding["correct"]:
            correct += 1
    return correct / len(findings)


def recall(findings: list, missed: list) -> float:
    """Return the share of all real differences that Claude found (0.0 to 1.0)."""
    correct = 0
    for finding in findings:
        if finding["correct"]:
            correct += 1
    return correct / (correct + len(missed))


def relevance_agreement(findings: list) -> float:
    """Return the share of correct findings where Claude's relevance matches the gold relevance."""
    correct = 0
    matches = 0
    for finding in findings:
        if finding["correct"]:
            correct += 1
            if finding["model_relevance"] == finding["gold_relevance"]:
                matches += 1
    return matches / correct


def main() -> None:
    product = read_product("evaluate", sorted(path.stem for path in GOLD_DIR.glob("*.json")))
    gold_file = GOLD_DIR / f"{product}.json"
    gold = json.loads(gold_file.read_text(encoding="utf-8"))
    findings = countable(gold["findings"])
    print(f"Findings that count: {len(findings)}")
    print(f"Precision: {precision(findings):.1%}")
    print(f"Recall:    {recall(findings, gold['missed']):.1%}")
    print(f"Relevance: {relevance_agreement(findings):.1%}")


if __name__ == "__main__":
    main()
