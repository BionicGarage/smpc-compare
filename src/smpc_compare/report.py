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


def render_card(group: dict, labels: dict) -> str:
    """Return one group of high or medium relevance as a highlighted box."""
    level = group["relevance"]
    quotes = "".join(render_quotes(finding, labels) for finding in group["findings"])
    return f"""<article class="{level}">
<span class="badge">{level.upper()}</span>
<h3>{escape(group["topic"])}</h3>
<p>{escape(group["summary"])}</p>
<details><summary>{labels["quotes"]}</summary>{quotes}</details>
</article>"""
