"""Merge findings about the same topic, so that the report mentions each only once."""

import json

from smpc_compare.compare import ask_claude

LANGUAGES = {"de": "German", "fr": "French", "it": "Italian", "en": "English"}


def highest_relevance(findings: list) -> str:
    """Return the highest relevance that occurs in the findings."""
    levels = []
    for finding in findings:
        levels.append(finding["relevance"])
    if "high" in levels:
        return "high"
    if "medium" in levels:
        return "medium"
    return "low"


def build_groups(findings: list, answer_groups: list) -> list:
    """Combine Claude's grouping with the original findings, in the order of the FI."""
    used_ids = [finding_id for group in answer_groups for finding_id in group["finding_ids"]]
    if sorted(used_ids) != sorted(finding["id"] for finding in findings):
        raise ValueError("Claude lost, repeated or invented a finding while merging.")

    groups = []
    for finding in findings:
        for group in answer_groups:
            members = [f for f in findings if f["id"] in group["finding_ids"]]
            # A group appears at the place of its first finding.
            if members and members[0] == finding:
                groups.append({**group, "relevance": highest_relevance(members), "findings": members})
    return groups


def merge_findings(client, findings: list, language: str = "de") -> dict:
    """Ask Claude which findings belong together; return the groups and the token usage."""
    findings_json = json.dumps(findings, ensure_ascii=False, indent=1)
    content = f"Report language: {LANGUAGES[language]}\n\n{findings_json}"
    answer = ask_claude(client, "merge_findings.md", "merge_schema.json", content)
    return {"groups": build_groups(findings, answer["groups"]), "usage": answer["usage"]}
