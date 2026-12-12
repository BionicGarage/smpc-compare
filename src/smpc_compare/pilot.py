"""Compare the SmPC sections of one product with their Swiss FI rubrics, one by one.

Usage:  python -m smpc_compare.pilot PRODUCT [sections]
Example: python -m smpc_compare.pilot kesimpta 5.1 5.2
Needs SMPC_API_KEY in .env. Run `python -m smpc_compare.cli PRODUCT` first.
"""

import json
import os
import sys
from datetime import datetime
from pathlib import Path

import anthropic
from dotenv import load_dotenv

from smpc_compare.compare import MODEL, compare_section
from smpc_compare.section_map import load_section_map
from smpc_compare.products import known_products, read_product

INTERIM = Path("data/interim")
RESULTS = Path("results")
SECTION_MAP_FILE = Path("data/section_map.json")
# In the order of the Swiss FI. Sections 1 and 7 to 10 only contain names, numbers
# and dates, which the prompt does not count as relevant differences.
SECTIONS = ["2", "6.1", "3"]
SECTIONS += ["4.1", "4.2", "4.3", "4.4", "4.5", "4.6", "4.7", "4.8", "4.9"]
SECTIONS += ["5.1", "5.2", "5.3", "6.2", "6.3", "6.4", "6.6", "6.5"]


def quote_found(quote: str, text: str) -> bool:
    """True if the quote appears in the text, ignoring extra spaces and line breaks.

    An empty quote is never "found": every text contains the empty string,
    so without this check an empty quote would always look correct.
    """
    if not quote.strip():
        return False
    return " ".join(quote.split()) in " ".join(text.split())


def quote_status(quote: str, text: str) -> str:
    """Return a short label for the printout: no quote, found or NOT FOUND."""
    if not quote.strip():
        return "no quote"
    if quote_found(quote, text):
        return "found"
    return "NOT FOUND"


def estimate_cost(usage: dict) -> float:
    """Return the cost in US dollars (Opus 5.5 prices per million tokens)."""
    return (
        usage["input_tokens"] * 4
        + usage["cache_write_tokens"] * 5
        + usage["cache_read_tokens"] * 0.20
        + usage["output_tokens"] * 20
    ) / 1_000_000


def run_section(
    client, product: str, smpc_text: str, fi_text: str, section: str, rubric: str
) -> float:
    """Compare one section, save the result, print it and return its cost."""
    result = compare_section(client, smpc_text, fi_text, section, rubric)

    stamp = datetime.now().strftime("%Y-%m-%d_%H%M")
    rubric_name = rubric.replace("/", "-")
    out_path = RESULTS / f"{product}_{section}_{rubric_name}_{stamp}.json"
    out_path.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"\n=== {section} ↔ {rubric} ===")
    print(f"Summary: {result['summary_de']}\n")
    for diff in result["differences"]:
        print(f"- [{diff['relevance']}] {diff['difference_type']}: {diff['description_de']}")
        print(f"  SmPC quote: {quote_status(diff['smpc_quote'], smpc_text)}")
        print(f"  FI quote:   {quote_status(diff['fi_quote'], fi_text)}")
    usage = result["usage"]
    cost = estimate_cost(usage)
    print(f"Tokens: {usage}, about ${cost:.3f}")
    print(f"Saved {out_path}")
    return cost


def main() -> None:
    product = read_product("pilot", known_products())
    load_dotenv()
    client = anthropic.Anthropic(api_key=os.getenv("SMPC_API_KEY"))
    smpc_text = (INTERIM / f"{product}_smpc_en.txt").read_text(encoding="utf-8")
    fi_text = (INTERIM / f"{product}_fi_de.txt").read_text(encoding="utf-8")
    section_map = load_section_map(SECTION_MAP_FILE)
    print(f"Product: {product}, model: {MODEL}")

    total_cost = 0
    for section in sys.argv[2:] or SECTIONS:
        rubrics = section_map[section]
        rubric = ", ".join(rubrics)
        cost = run_section(client, product, smpc_text, fi_text, section, rubric)
        total_cost += cost
    print(f"\nTotal cost: about ${total_cost:.2f}")


if __name__ == "__main__":
    main()
