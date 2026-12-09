"""Turn the merged findings into an HTML report."""

from html import escape


def count_relevance(groups: list) -> dict:
    """Count the groups per relevance, for example {"high": 3, "medium": 5, "low": 2}."""
    counts = {"high": 0, "medium": 0, "low": 0}
    for group in groups:
        level = group["relevance"]
        counts[level] += 1
    return counts


def render_quotes(finding: dict, labels: dict) -> str:
    """Return the two quotes of a finding as HTML, the FI first."""
    cells = ""
    for name, quote in [("FI", finding["fi_quote"]), ("SmPC", finding["smpc_quote"])]:
        text = f"«{escape(quote)}»" if quote else labels["no_quote"]
        cells += f"<div><b>{name} ({finding['section']})</b>{text}</div>"
    return f'<div class="q">{cells}</div>'


def find_places(findings: list) -> str:
    """Return the FI rubrics of the findings, each only once."""
    rubrics = [finding["rubric"] for finding in findings]
    # The keys of a dictionary are unique and keep their order.
    return " · ".join(dict.fromkeys(rubrics))


def render_card(group: dict, labels: dict) -> str:
    """Return one group of high or medium relevance as a highlighted box."""
    level = group["relevance"]
    quotes = "".join(render_quotes(finding, labels) for finding in group["findings"])
    return f"""<article class="{level}">
<span class="badge">{level.upper()}</span>
<h3>{escape(group["topic"])}</h3>
<p>{escape(group["summary"])}</p>
<p class="loc">{labels["found_in"]}: {escape(find_places(group["findings"]))}</p>
<details><summary>{labels["quotes"]}</summary>{quotes}</details>
</article>"""


def render_low_list(groups: list) -> str:
    """Return the groups of low relevance as a plain list."""
    items = ""
    for group in groups:
        topic = escape(group["topic"])
        summary = escape(group["summary"])
        items += f"<li>{topic}: {summary}</li>"
    return f"<ul>{items}</ul>"


def render_section(rubric: str, groups: list, labels: dict) -> str:
    """Return one FI rubric: high first, then medium, then the plain low list."""
    html = f"<section><h2>{escape(rubric)}</h2>"
    for level in ["high", "medium"]:
        for group in groups:
            if group["relevance"] == level:
                html += render_card(group, labels)
    low_groups = [group for group in groups if group["relevance"] == "low"]
    if low_groups:
        html += f'<div class="low"><h4>Low</h4>{render_low_list(low_groups)}</div>'
    return html + "</section>"
