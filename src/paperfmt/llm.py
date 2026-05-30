import json
import os

from .models import FormatRule, RuleSet, Source


SYSTEM_PROMPT = """You are a document structure analyzer for academic papers.
Analyze the provided paragraphs and identify heading levels.

Return ONLY a JSON object like:
{
  "headings": [
    {"paragraph_index": 0, "level": 1, "text": "Introduction"},
    {"paragraph_index": 5, "level": 2, "text": "Background"}
  ]
}

Rules:
- Level 1 headings are main section titles (like chapter titles)
- Level 2 headings are subsections
- Level 3 headings are sub-subsections
- If a paragraph is not a heading, do not include it
- paragraph_index is 0-based
"""


def identify_headings(paragraphs: list[str], client) -> list[dict]:
    """Use LLM to identify heading paragraphs and their levels.

    Args:
        paragraphs: List of paragraph text strings.
        client: OpenAI-compatible client instance.

    Returns:
        List of {"paragraph_index": int, "level": int, "text": str} dicts.
    """
    api_key = os.environ.get("DEEPSEEK_API_KEY")
    if not api_key:
        return []
    text = "\n---\n".join(
        f"[{i}] {p}" for i, p in enumerate(paragraphs)
    )

    response = client.chat.completions.create(
        model=os.environ.get("DEEPSEEK_MODEL", "deepseek-chat"),
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": f"Analyze headings:\n\n{text}"},
        ],
        temperature=0.1,
        max_tokens=2000,
    )

    content = response.choices[0].message.content
    try:
        data = json.loads(content)
    except json.JSONDecodeError:
        content = content.strip()
        if content.startswith("```"):
            lines = content.split("\n")
            content = "\n".join(lines[1:-1])
        try:
            data = json.loads(content)
        except json.JSONDecodeError:
            return []

    return data.get("headings", [])


def analyze_structure(paragraphs: list[str], client) -> RuleSet:
    """Analyze document structure using LLM.

    Args:
        paragraphs: List of paragraph texts from a document.
        client: OpenAI-compatible client instance.

    Returns:
        RuleSet with LLM-identified structure rules.
    """
    headings = identify_headings(paragraphs, client)

    rules = []
    for h in headings:
        rules.append(FormatRule(
            target=f"paragraph_{h['paragraph_index']}",
            category="heading",
            properties={
                "heading_level": h["level"],
                "text": h.get("text", ""),
            },
            source=Source.LLM,
        ))

    return RuleSet(source=Source.LLM, rules=rules)
