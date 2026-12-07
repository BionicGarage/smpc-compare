"""Stage 3: compare one SmPC section with its Swiss FI rubric using Claude."""

import json
from pathlib import Path

PROMPTS = Path("prompts")
MODEL = "claude-opus-5-5"


def build_user_message(smpc_text: str, fi_text: str, section: str, rubric: str) -> str:
    """Return the user message: the focus pair plus both full documents."""
    return (
        f"Focus: EMA SmPC section {section} and Swiss FI rubric «{rubric}».\n"
        "Both full documents follow as reference.\n\n"
        f"<smpc>\n{smpc_text}\n</smpc>\n\n"
        f"<fi>\n{fi_text}\n</fi>"
    )


def compare_section(client, smpc_text: str, fi_text: str, section: str, rubric: str) -> dict:
    """Ask Claude for the differences and return them as a dictionary."""
    system_prompt = (PROMPTS / "compare_section.md").read_text(encoding="utf-8")
    schema = json.loads((PROMPTS / "comparison_schema.json").read_text(encoding="utf-8"))

    response = client.beta.messages.create(
        model=MODEL,
        max_tokens=16000,
        system=system_prompt,
        messages=[{"role": "user", "content": build_user_message(smpc_text, fi_text, section, rubric)}],
        output_config={"effort": "high", "format": {"type": "json_schema", "schema": schema}},
        # If a safety filter declines, the API retries on a suitable fallback model.
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",
    )
    if response.stop_reason != "end_turn":
        raise RuntimeError(f"Claude stopped early: {response.stop_reason}")

    text = next(block.text for block in response.content if block.type == "text")
    result = json.loads(text)
    result["usage"] = {
        "input_tokens": response.usage.input_tokens,
        "output_tokens": response.usage.output_tokens,
    }
    return result
