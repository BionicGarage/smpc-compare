"""Stage 3: compare one SmPC section with its Swiss FI rubric using Claude."""

import json
from pathlib import Path

PROMPTS = Path("prompts")
MODEL = "claude-opus-5-5"


def build_documents(smpc_text: str, fi_text: str) -> str:
    """Return both full documents. This part is the same for every section."""
    return f"<smpc>\n{smpc_text}\n</smpc>\n\n<fi>\n{fi_text}\n</fi>"


def build_focus(section: str, rubric: str) -> str:
    """Return the instruction that changes from section to section."""
    return f"Focus: EMA SmPC section {section} and Swiss FI rubric «{rubric}»."


def build_user_content(smpc_text: str, fi_text: str, section: str, rubric: str) -> list:
    """Return the user message as two blocks: documents first, then the focus.

    The documents block is marked for prompt caching. Because it comes first
    and never changes, the next section's request can read it from the cache
    instead of paying for all ~60,000 document tokens again.
    """
    return [
        {
            "type": "text",
            "text": build_documents(smpc_text, fi_text),
            "cache_control": {"type": "ephemeral"},
        },
        {"type": "text", "text": build_focus(section, rubric)},
    ]


def ask_claude(client, prompt_file: str, schema_file: str, content) -> dict:
    """Send one request to Claude and return the JSON answer as a dictionary."""
    system_prompt = (PROMPTS / prompt_file).read_text(encoding="utf-8")
    schema = json.loads((PROMPTS / schema_file).read_text(encoding="utf-8"))

    response = client.beta.messages.create(
        model=MODEL,
        max_tokens=32000,
        timeout=1200,  # seconds; long answers need an explicit time limit
        system=system_prompt,
        messages=[{"role": "user", "content": content}],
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
        "cache_write_tokens": response.usage.cache_creation_input_tokens or 0,
        "cache_read_tokens": response.usage.cache_read_input_tokens or 0,
        "output_tokens": response.usage.output_tokens,
    }
    return result


def compare_section(client, smpc_text: str, fi_text: str, section: str, rubric: str) -> dict:
    """Ask Claude for the differences and return them as a dictionary."""
    content = build_user_content(smpc_text, fi_text, section, rubric)
    return ask_claude(client, "compare_section.md", "comparison_schema.json", content)
