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


def rubric_name(rubric: str, labels: dict) -> str:
    """Return the FI rubric in the report language; German if there is no translation."""
    return labels.get("rubrics", {}).get(rubric, rubric)


def find_places(findings: list, labels: dict) -> str:
    """Return the FI rubrics of the findings, each only once."""
    rubrics = [rubric_name(finding["rubric"], labels) for finding in findings]
    # The keys of a dictionary are unique and keep their order.
    return " · ".join(dict.fromkeys(rubrics))


def render_card(group: dict, labels: dict, with_quotes: bool = True) -> str:
    """Return one group of high or medium relevance as a highlighted box."""
    level = group["relevance"]
    quotes = ""
    if with_quotes:
        cells = "".join(render_quotes(finding, labels) for finding in group["findings"])
        quotes = f"<details><summary>{labels['quotes']}</summary>{cells}</details>"
    return f"""<article class="{level}">
<h3>{escape(group["topic"])}</h3>
<p>{escape(group["summary"])}</p>
<p class="loc">{labels["found_in"]}: {escape(find_places(group["findings"], labels))}</p>
{quotes}
</article>"""


def render_low_list(groups: list) -> str:
    """Return the groups of low relevance as a plain list."""
    items = ""
    for group in groups:
        topic = escape(group["topic"])
        summary = escape(group["summary"])
        items += f"<li>{topic}: {summary}</li>"
    return f"<ul>{items}</ul>"


def render_section(rubric: str, groups: list, labels: dict, with_quotes: bool = True) -> str:
    """Return one FI rubric: high first, then medium, then the plain low list."""
    html = f"<section><h2>{escape(rubric_name(rubric, labels))}</h2>"
    for level in ["high", "medium"]:
        for group in groups:
            if group["relevance"] == level:
                html += render_card(group, labels, with_quotes)
    low_groups = [group for group in groups if group["relevance"] == "low"]
    if low_groups:
        html += f'<div class="low">{render_low_list(low_groups)}</div>'
    return html + "</section>"


def render_header(product: str, versions: dict, groups: list, labels: dict) -> str:
    """Return the title, the compared versions, the counts and the key differences."""
    numbers = ""
    for level, count in count_relevance(groups).items():
        # The color shows the level; aria-label names it for screen readers.
        numbers += f'<div class="{level[0]}" aria-label="{level}"><b>{count}</b></div>'
    topics = [escape(group["topic"]) for group in groups if group["relevance"] == "high"]
    key_points = "".join(f"<li>{topic}</li>" for topic in topics)
    return f"""<h1>{escape(product)}: {labels["title"]}</h1>
<p class="sub">FI: {escape(versions["fi"])}<br>SmPC: {escape(versions["smpc"])}</p>
<p class="legend">{labels["relevance"]}</p>
<div class="counts">{numbers}</div>
<div class="top"><h2>{labels["key_points"]}</h2><ol>{key_points}</ol></div>"""


def render_page(
    header: str, groups: list, css: str, labels: dict, language: str, with_quotes: bool = True
) -> str:
    """Return the complete HTML page, with the FI rubrics in the order of the groups."""
    sections = ""
    rubrics = [group["findings"][0]["rubric"] for group in groups]
    for rubric in dict.fromkeys(rubrics):
        members = [group for group in groups if group["findings"][0]["rubric"] == rubric]
        sections += render_section(rubric, members, labels, with_quotes)
    return f"""<!DOCTYPE html><html lang="{language}"><head><meta charset="utf-8">
<title>{labels["title"]}</title><style>{css}</style></head>
<body><main>{header}{sections}<footer>{labels["footer"]}</footer></main></body></html>"""
