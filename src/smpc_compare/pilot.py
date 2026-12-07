"""Pilot run: compare one Alecensa SmPC section with its Swiss FI rubric.

Usage:  python -m smpc_compare.pilot
Needs SMPC_API_KEY in .env. Run `python -m smpc_compare.cli` first.
"""

import json
import os
from datetime import datetime
from pathlib import Path

import anthropic
from dotenv import load_dotenv

from smpc_compare.compare import MODEL, compare_section

INTERIM = Path("data/interim")
RESULTS = Path("results")
SECTION = "4.1"
RUBRIC = "Indikationen/Anwendungsmöglichkeiten"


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


def main() -> None:
    load_dotenv()
    client = anthropic.Anthropic(api_key=os.getenv("SMPC_API_KEY"))
    smpc_text = (INTERIM / "alecensa_smpc_en.txt").read_text(encoding="utf-8")
    fi_text = (INTERIM / "alecensa_fi_de.txt").read_text(encoding="utf-8")

    result = compare_section(client, smpc_text, fi_text, SECTION, RUBRIC)

    stamp = datetime.now().strftime("%Y-%m-%d_%H%M")
    rubric_name = RUBRIC.replace("/", "-")
    out_path = RESULTS / f"alecensa_{SECTION}_{rubric_name}_{stamp}.json"
    out_path.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"Model: {MODEL}\nSummary: {result['summary_de']}\n")
    for diff in result["differences"]:
        print(f"- [{diff['training_relevance']}] {diff['difference_type']}: {diff['description_de']}")
        print(f"  SmPC quote: {quote_status(diff['smpc_quote'], smpc_text)}")
        print(f"  FI quote:   {quote_status(diff['fi_quote'], fi_text)}")
    usage = result["usage"]
    cost = usage["input_tokens"] * 4 / 1e6 + usage["output_tokens"] * 20 / 1e6
    print(f"\nTokens: {usage['input_tokens']} in / {usage['output_tokens']} out, about ${cost:.3f}")
    print(f"Saved {out_path}")


if __name__ == "__main__":
    main()
