from docx import Document
from .models import RuleSet, FormatRule, FormatResult


def apply_rules(source_path: str, rule_set: RuleSet, output_path: str,
                api_key: str = None) -> list[str]:
    doc = Document(source_path)
    warnings = []

    if api_key:
        headings = _detect_headings_via_llm(doc, api_key)
        _apply_llm_headings(doc, headings)

    style_rules = {r.target: r for r in rule_set.rules if r.category in ("paragraph", "character")}
    page_rules = [r for r in rule_set.rules if r.category == "page"]
    if page_rules:
        _apply_page_rules(doc, page_rules[0])

    # Diagnose: show available rules and target styles
    target_styles = set(p.style.name for p in doc.paragraphs if p.style)
    rule_styles = set(style_rules.keys())
    unmatched = target_styles - rule_styles - {"Normal"}
    if unmatched:
        warnings.append(f"未匹配的样式: {', '.join(sorted(unmatched))}，将这些段落按 Normal 处理")

    _apply_paragraph_rules(doc, style_rules, unmatched)
    doc.save(output_path)
    return warnings


def _apply_page_rules(doc: Document, rule: FormatRule) -> None:
    props = rule.properties
    for section in doc.sections:
        if "margin_top" in props:
            section.top_margin = props["margin_top"]
        if "margin_bottom" in props:
            section.bottom_margin = props["margin_bottom"]
        if "margin_left" in props:
            section.left_margin = props["margin_left"]
        if "margin_right" in props:
            section.right_margin = props["margin_right"]


def _apply_paragraph_rules(doc: Document, style_rules: dict[str, FormatRule],
                            unmatched: set[str] | None = None) -> None:
    if unmatched is None:
        unmatched = set()
    default_rule = style_rules.get("Normal")
    for para in doc.paragraphs:
        style_name = para.style.name if para.style else "Normal"
        rule = style_rules.get(style_name)
        # Fallback: if style not in rules, use Normal
        if rule is None and style_name in unmatched:
            rule = default_rule
        if rule is None:
            continue
        props = rule.properties

        # Merge runs to ensure uniform formatting within paragraph
        if len(para.runs) > 1:
            combined = "".join(r.text for r in para.runs)
            for r in para.runs:
                r.text = ""
            para.runs[0].text = combined

        for run in para.runs:
            if "font_name" in props:
                run.font.name = props["font_name"]
            if "font_size" in props:
                run.font.size = props["font_size"]
            if "bold" in props:
                run.font.bold = props["bold"]
            if "italic" in props:
                run.font.italic = props["italic"]

        pf = para.paragraph_format
        if pf is not None:
            if "line_spacing" in props:
                pf.line_spacing = props["line_spacing"]
            if "space_before" in props:
                pf.space_before = props["space_before"]
            if "space_after" in props:
                pf.space_after = props["space_after"]
            if "first_line_indent" in props:
                pf.first_line_indent = props["first_line_indent"]
            if "alignment" in props:
                pf.alignment = props["alignment"]


def format_document(target: str, template: str | None = None,
                    output: str | None = None) -> FormatResult:
    from pathlib import Path
    from .template_analyzer import extract_styles

    if output is None:
        p = Path(target)
        output = str(p.parent / f"{p.stem}_formatted.docx")

    try:
        Document(target)
    except Exception as e:
        return FormatResult(success=False, exit_code=2, output_path="",
                            warnings=[f"Failed to open target: {e}"])

    if template:
        try:
            ruleset = extract_styles(template)
        except Exception as e:
            return FormatResult(success=False, exit_code=2, output_path="",
                                warnings=[f"Failed to read template: {e}"])
    else:
        from .standards import get_standard
        try:
            ruleset = get_standard("apa7")
        except ValueError as e:
            return FormatResult(success=False, exit_code=2, output_path="",
                                warnings=[str(e)])

    warnings = apply_rules(target, ruleset, output)
    return FormatResult(
        success=len(warnings) == 0,
        exit_code=1 if warnings else 0,
        output_path=output,
        applied_rules=len(ruleset.rules),
        warnings=warnings,
    )


def analyze_document(target: str, template: str) -> FormatResult:
    """Analyze formatting differences between target and template."""
    from .template_analyzer import extract_styles
    from docx import Document
    try:
        tpl_rules = extract_styles(template)
        doc = Document(target)
        tgt_rules = extract_styles(target)
        differences = {"paragraph_count": len(doc.paragraphs),
                       "template_rules_count": len(tpl_rules.rules),
                       "target_rules_count": len(tgt_rules.rules)}
        return FormatResult(
            success=True, exit_code=0, output_path="",
            differences=differences,
        )
    except Exception as e:
        return FormatResult(
            success=False, exit_code=2, output_path="",
            warnings=[f"Analysis failed: {e}"],
        )


def clean_blank_paragraphs(doc: Document) -> None:
    """Remove empty paragraphs and excess whitespace."""
    paragraphs = doc.paragraphs
    to_remove = [i for i, p in enumerate(paragraphs) if p.text.strip() == ""]
    for i in reversed(to_remove):
        elem = paragraphs[i]._element
        elem.getparent().remove(elem)


def accept_all_changes(doc: Document) -> None:
    """Accept all tracked changes in the document."""
    raise NotImplementedError(
        "python-docx does not natively support tracked changes acceptance. "
        "Open the document in Word and accept all changes manually, then re-run paperfmt."
    )


def _detect_headings_via_llm(doc: Document, api_key: str) -> list[dict]:
    """Use DeepSeek LLM to identify headings in a document."""
    import httpx
    from openai import OpenAI
    from .llm import identify_headings

    transport = httpx.HTTPTransport(retries=1)
    http_client = httpx.Client(transport=transport, proxies=None)
    client = OpenAI(api_key=api_key, base_url="https://api.deepseek.com",
                    http_client=http_client)
    paragraphs = [p.text for p in doc.paragraphs]
    return identify_headings(paragraphs, client)


def _apply_llm_headings(doc: Document, headings: list[dict]) -> None:
    """Set Word heading styles based on LLM identification."""
    for h in headings:
        idx = h["paragraph_index"]
        level = h["level"]
        if idx < len(doc.paragraphs):
            style_name = f"Heading {level}"
            try:
                doc.paragraphs[idx].style = style_name
            except KeyError:
                pass
