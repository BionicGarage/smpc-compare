"""Build the public website in docs/ from saved results: no API calls, no quotes.

Usage:  python -m smpc_compare.make_site
Run `python -m smpc_compare.make_report PRODUCT en` for each product first.

The pages leave out all quotes from the label texts. They show only Claude's
summaries and the expert's ratings, so no label text is republished.
"""

import json
import re
from html import escape
from pathlib import Path

from smpc_compare.evaluate import countable, precision, recall, relevance_agreement
from smpc_compare.pilot import RESULTS
from smpc_compare.report import render_header, render_page

DOCS = Path("docs")
GOLD_DIR = Path("data/gold")
TEMPLATES = Path("templates")
# Product and its role in development, in the order shown on the website.
PRODUCTS = {
    "kesimpta": "Held out: rules were not tuned on it",
    "alecensa": "Development product, sections 4.1 to 4.9 only",
}
LEVELS = {"high": "high", "medium": "medium", "low": "low", None: "not a real difference"}


def disagreements(findings: list) -> list:
    """Return the findings that are not real differences or that the expert rated differently."""
    result = []
    for finding in findings:
        if finding["correct"] is False or finding["model_relevance"] != finding["gold_relevance"]:
            result.append(finding)
    return result


def clean_comment(comment: str) -> str:
    """Remove the date and name in front of an expert comment."""
    return re.sub(r"^(Rated by Nikolaus[^:]*:|\d{4}-\d{2}-\d{2}(, Nikolaus)?:)\s*", "", comment)


def score_row(product: str, role: str, gold: dict) -> str:
    """Return one row of the results table."""
    findings = countable(gold["findings"])
    correct = [finding for finding in findings if finding["correct"]]
    matches = [f for f in correct if f["model_relevance"] == f["gold_relevance"]]
    cells = [
        f'<a href="{product}.html">{product.capitalize()}</a>', role,
        f"{precision(findings):.1%} ({len(correct)}/{len(findings)})",
        f"{recall(findings, gold['missed']):.1%} ({len(correct)}/{len(correct) + len(gold['missed'])})",
        f"{relevance_agreement(findings):.1%} ({len(matches)}/{len(correct)})",
    ]
    return "<tr>" + "".join(f"<td>{cell}</td>" for cell in cells) + "</tr>"


def disagreement_rows(gold: dict) -> str:
    """Return a table row for every finding where tool and expert disagree."""
    rows = ""
    for finding in disagreements(countable(gold["findings"])):
        rows += (f"<tr><td>{finding['id']}</td><td>{escape(finding['topic'])}</td>"
                 f"<td>{LEVELS[finding['model_relevance']]}</td>"
                 f"<td><b>{LEVELS[finding['gold_relevance']]}</b></td>"
                 f"<td>{escape(clean_comment(finding['comment']))}</td></tr>")
    for missed in gold["missed"]:
        rows += (f"<tr><td>{missed['section']}</td><td>{escape(missed['topic'])}</td>"
                 f"<td>missed</td><td><b>{missed['gold_relevance']}</b></td>"
                 f"<td>{escape(clean_comment(missed['description']))}</td></tr>")
    return rows


def readme_part(readme: str, start: str, end: str) -> str:
    """Return the README text between two markers, for example the Mermaid diagram."""
    return readme.split(start, 1)[1].split(end, 1)[0]


def render_index(golds: dict, css: str) -> str:
    """Return the start page: results, demo, architecture and where tool and expert disagreed."""
    readme = Path("README.md").read_text(encoding="utf-8")
    diagram = readme_part(readme, "```mermaid\n", "```")
    scores = "".join(score_row(p, role, golds[p]) for p, role in PRODUCTS.items())
    disagree = ""
    for product in PRODUCTS:
        disagree += (f"<h3>{product.capitalize()}</h3><table><tr><th>ID</th><th>Topic (German, as found)</th>"
                     f"<th>Tool</th><th>Expert</th><th>Expert's reason</th></tr>"
                     f"{disagreement_rows(golds[product])}</table>")
    template = (TEMPLATES / "site_index.html").read_text(encoding="utf-8")
    return (template.replace("{css}", css).replace("{scores}", scores)
            .replace("{diagram}", escape(diagram)).replace("{disagreements}", disagree))


def main() -> None:
    labels = json.loads((TEMPLATES / "labels.json").read_text(encoding="utf-8"))["en"]
    css = (TEMPLATES / "report.css").read_text(encoding="utf-8")
    golds = {}
    for product in PRODUCTS:
        saved = json.loads((RESULTS / f"report_{product}_en.json").read_text(encoding="utf-8"))
        header = render_header(product.capitalize(), saved["versions"], saved["groups"], labels)
        back = '<p><a href="index.html">← smpc-compare</a></p>'
        page = render_page(back + header, saved["groups"], css, labels, "en", with_quotes=False)
        (DOCS / f"{product}.html").write_text(page, encoding="utf-8")
        golds[product] = json.loads((GOLD_DIR / f"{product}.json").read_text(encoding="utf-8"))
    (DOCS / "index.html").write_text(render_index(golds, css), encoding="utf-8")
    print(f"Saved the website in {DOCS}/. Open {DOCS}/index.html to check it.")


if __name__ == "__main__":
    main()
