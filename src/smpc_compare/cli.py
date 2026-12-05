"""Command line entry point: run stage 1 for one product.

Usage:  python -m smpc_compare.cli
"""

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
    smpc_pdf = RAW / "alecensa-epar-product-information_en.pdf"
    fi_pdf = RAW / "alecensa-swissmedic-professional-information_de.pdf"

    # 1. SmPC: extract the text, keep only Annex I,
    #    save it as INTERIM / "alecensa_smpc_en.txt"
    # 2. Fachinformation: extract the text,
    #    save it as INTERIM / "alecensa_fi_de.txt"
    # 3. print() a short message for each saved file

    smpc_text = extract_text(smpc_pdf)
    smpc_text = keep_annex_i(smpc_text)
    smpc_text = remove_page_numbers(smpc_text)
    smpc_out = INTERIM / "alecensa_smpc_en.txt"
    save_text(smpc_text, smpc_out)
    print(f"Saved {smpc_out}")

    fi_text = extract_text(fi_pdf)
    fi_text = remove_fi_footer(fi_text)
    fi_out = INTERIM / "alecensa_fi_de.txt"
    save_text(fi_text, fi_out)
    print(f"Saved {fi_out}")


if __name__ == "__main__":
    main()
