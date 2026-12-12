"""Create the HTML report from the newest results.

Usage:  python -m smpc_compare.make_report PRODUCT [de|fr|it|en]
Needs SMPC_API_KEY in .env. Run `python -m smpc_compare.pilot` first.
"""

import json
import os
import sys
from pathlib import Path

import anthropic
from dotenv import load_dotenv

from smpc_compare.merge import merge_findings
from smpc_compare.pilot import INTERIM, RESULTS, SECTION_MAP_FILE, SECTIONS, estimate_cost
from smpc_compare.report import render_header, render_page
from smpc_compare.section_map import load_section_map
from smpc_compare.versions import find_fi_status, find_fi_version
from smpc_compare.products import known_products, read_product

TEMPLATES = Path("templates")


def load_findings(results_dir: Path, product: str, section_map: dict) -> list:
    """Return the findings of the newest result of each section."""
    findings = []
    for section in SECTIONS:
        files = sorted(results_dir.glob(f"{product}_{section}_*.json"))
        if not files:
            print(f"No result for section {section}, it is missing in the report.")
            continue
        result = json.loads(files[-1].read_text(encoding="utf-8"))
        for number, finding in enumerate(result["differences"], start=1):
            finding["id"] = f"{section}-{number:02d}"
            finding["section"] = section
            finding["rubric"] = ", ".join(section_map[section])
            findings.append(finding)
    return findings


def find_versions(product: str, labels: dict) -> dict:
    """Return the version of the FI and the date of the SmPC, in the report language."""
    fi_text = (INTERIM / f"{product}_fi_de.txt").read_text(encoding="utf-8")
    sources = json.loads(Path("data/sources.json").read_text(encoding="utf-8"))
    status = find_fi_status(fi_text)
    for german, translated in labels["months"].items():
        status = status.replace(german, translated)
    fi_version = find_fi_version(fi_text) or f"{labels['fi_status']} {status}"
    return {"fi": fi_version, "smpc": f"EMA, {sources[product]['smpc_en']['last_updated']}"}


def main() -> None:
    load_dotenv()
    product = read_product("make_report", known_products())
    language = sys.argv[2] if len(sys.argv) > 2 else "de"
    labels = json.loads((TEMPLATES / "labels.json").read_text(encoding="utf-8"))[language]
    css = (TEMPLATES / "report.css").read_text(encoding="utf-8")
    findings = load_findings(RESULTS, product, load_section_map(SECTION_MAP_FILE))
    versions = find_versions(product, labels)  # before the paid API call, so errors cost nothing
    client = anthropic.Anthropic(api_key=os.getenv("SMPC_API_KEY"))
    merged = merge_findings(client, findings, language)
    groups = merged["groups"]
    header = render_header(product.capitalize(), versions, groups, labels)
    out_path = RESULTS / f"report_{product}_{language}.html"
    # Keep the merged groups, so the report and the website can be rebuilt without the API.
    saved = {"product": product, "language": language, "versions": versions, "groups": groups}
    data_path = out_path.with_suffix(".json")
    data_path.write_text(json.dumps(saved, ensure_ascii=False, indent=1), encoding="utf-8")
    out_path.write_text(render_page(header, groups, css, labels, language), encoding="utf-8")
    print(f"{len(findings)} findings -> {len(groups)} topics")
    print(f"Saved {out_path}, about ${estimate_cost(merged['usage']):.2f}")


if __name__ == "__main__":
    main()
