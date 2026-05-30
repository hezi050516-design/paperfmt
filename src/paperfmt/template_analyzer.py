from docx import Document
from docx.enum.style import WD_STYLE_TYPE
from .models import FormatRule, RuleSet, Source


def _extract_style_rules(document: Document) -> list[FormatRule]:
    rules = []
    for style in document.styles:
        if style.type is None:
            continue
        if style.type == WD_STYLE_TYPE.PARAGRAPH:
            category = "paragraph"
        elif style.type == WD_STYLE_TYPE.CHARACTER:
            category = "character"
        else:
            continue

        if not hasattr(style, "font"):
            continue
        props: dict[str, object] = {}
        font = style.font
        if font.name:
            props["font_name"] = font.name
        if font.size:
            props["font_size"] = font.size
        if font.bold is not None:
            props["bold"] = font.bold
        if font.italic is not None:
            props["italic"] = font.italic
        if font.color and font.color.rgb:
            props["font_color"] = str(font.color.rgb)

        if hasattr(style, "paragraph_format") and category == "paragraph":
            pf = style.paragraph_format
            if pf.line_spacing is not None:
                props["line_spacing"] = pf.line_spacing
            if pf.space_before is not None:
                props["space_before"] = pf.space_before
            if pf.space_after is not None:
                props["space_after"] = pf.space_after
            if pf.first_line_indent is not None:
                props["first_line_indent"] = pf.first_line_indent
            if pf.alignment is not None:
                props["alignment"] = pf.alignment

        rules.append(FormatRule(
            target=style.name if style.name else "Normal",
            category=category,
            properties=props,
            source=Source.TEMPLATE,
        ))
    return rules


def _extract_page_rules(document: Document) -> list[FormatRule]:
    rules = []
    for section in document.sections:
        props: dict[str, object] = {}
        if section.top_margin is not None:
            props["margin_top"] = section.top_margin
        if section.bottom_margin is not None:
            props["margin_bottom"] = section.bottom_margin
        if section.left_margin is not None:
            props["margin_left"] = section.left_margin
        if section.right_margin is not None:
            props["margin_right"] = section.right_margin
        if section.page_width is not None:
            props["page_width"] = section.page_width
        if section.page_height is not None:
            props["page_height"] = section.page_height
        if props:
            rules.append(FormatRule(
                target="page",
                category="page",
                properties=props,
                source=Source.TEMPLATE,
            ))
    return rules


def extract_styles(template_path: str) -> RuleSet:
    """Extract all formatting rules from a template .docx file."""
    document = Document(template_path)
    rules = _extract_style_rules(document) + _extract_page_rules(document)
    return RuleSet(source=Source.TEMPLATE, rules=rules)
