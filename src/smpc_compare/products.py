"""Read the product name from the command line, the same way for every command."""

import json
import sys
from pathlib import Path

SOURCES_FILE = Path("data/sources.json")


def known_products() -> list:
    """Return the products listed in data/sources.json."""
    return list(json.loads(SOURCES_FILE.read_text(encoding="utf-8")))


def read_product(command: str, products: list) -> str:
    """Return the product given on the command line, or stop with a short help."""
    if len(sys.argv) < 2 or sys.argv[1] not in products:
        print(f"Usage: python -m smpc_compare.{command} PRODUCT")
        print("Products:", ", ".join(products))
        sys.exit(1)
    return sys.argv[1]
