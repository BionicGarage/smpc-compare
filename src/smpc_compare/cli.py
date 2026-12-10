"""Command line entry point: run stage 1 for one product.

Usage:  python -m smpc_compare.cli [product]
"""

import sys
from pathlib import Path

from smpc_compare.extract import (
    extract_text, 
    keep_annex_i, 
    save_text, 
    remove_page_numbers, 
    remove_fi_footer,
)

RAW = Path("data/raw")
INTERIM = Path("data/interim")


def main() -> None:
    product = sys.argv[1] if len(sys.argv) > 1 else "alecensa"
    smpc_pdf = RAW / f"{product}-epar-product-information_en.pdf"
    fi_pdf = RAW / f"{product}-swissmedic-professional-information_de.pdf"

    smpc_text = extract_text(smpc_pdf)
    smpc_text = keep_annex_i(smpc_text)
    smpc_text = remove_page_numbers(smpc_text)
    smpc_out = INTERIM / f"{product}_smpc_en.txt"
    save_text(smpc_text, smpc_out)
    print(f"Saved {smpc_out}")

    fi_text = extract_text(fi_pdf)
    fi_text = remove_fi_footer(fi_text)
    fi_out = INTERIM / f"{product}_fi_de.txt"
    save_text(fi_text, fi_out)
    print(f"Saved {fi_out}")


if __name__ == "__main__":
    main()
