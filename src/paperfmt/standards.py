from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from .models import FormatRule, RuleSet, Source


def get_standard(name: str) -> RuleSet:
    standards = {
        "apa7": _apa7,
        "mla9": _mla9,
        "chicago": _chicago,
        "cn-thesis": _cn_thesis,
    }
    if name not in standards:
        valid = ", ".join(standards.keys())
        raise ValueError(f"Unknown standard: {name}. Valid options: {valid}")
    return standards[name]()


def list_standards() -> list[str]:
    return ["apa7", "mla9", "chicago", "cn-thesis"]


def _make_rule(target: str, category: str, **props) -> FormatRule:
    return FormatRule(target=target, category=category, properties=props, source=Source.STANDARD)


def _apa7() -> RuleSet:
    rules = [
        _make_rule("Normal", "paragraph",
                   font_name="Times New Roman", font_size=Pt(12),
                   line_spacing=2.0, alignment=WD_ALIGN_PARAGRAPH.LEFT),
        _make_rule("Heading 1", "paragraph",
                   font_name="Times New Roman", font_size=Pt(12),
                   bold=True, alignment=WD_ALIGN_PARAGRAPH.CENTER),
        _make_rule("Heading 2", "paragraph",
                   font_name="Times New Roman", font_size=Pt(12),
                   bold=True, alignment=WD_ALIGN_PARAGRAPH.LEFT),
        _make_rule("page", "page",
                   margin_top=Cm(2.54), margin_bottom=Cm(2.54),
                   margin_left=Cm(2.54), margin_right=Cm(2.54)),
    ]
    return RuleSet(source=Source.STANDARD, rules=rules)


def _mla9() -> RuleSet:
    rules = [
        _make_rule("Normal", "paragraph",
                   font_name="Times New Roman", font_size=Pt(12),
                   line_spacing=2.0, alignment=WD_ALIGN_PARAGRAPH.LEFT,
                   first_line_indent=Cm(1.27)),
        _make_rule("Heading 1", "paragraph",
                   font_name="Times New Roman", font_size=Pt(12),
                   bold=False, alignment=WD_ALIGN_PARAGRAPH.LEFT),
        _make_rule("page", "page",
                   margin_top=Cm(2.54), margin_bottom=Cm(2.54),
                   margin_left=Cm(2.54), margin_right=Cm(2.54)),
    ]
    return RuleSet(source=Source.STANDARD, rules=rules)


def _chicago() -> RuleSet:
    rules = [
        _make_rule("Normal", "paragraph",
                   font_name="Times New Roman", font_size=Pt(12),
                   line_spacing=2.0, first_line_indent=Cm(1.27)),
        _make_rule("Heading 1", "paragraph",
                   font_name="Times New Roman", font_size=Pt(14),
                   bold=True, alignment=WD_ALIGN_PARAGRAPH.CENTER),
        _make_rule("page", "page",
                   margin_top=Cm(2.54), margin_bottom=Cm(2.54),
                   margin_left=Cm(2.54), margin_right=Cm(2.54)),
    ]
    return RuleSet(source=Source.STANDARD, rules=rules)


def _cn_thesis() -> RuleSet:
    rules = [
        _make_rule("Normal", "paragraph",
                   font_name="宋体", font_size=Pt(12),
                   line_spacing=1.5, first_line_indent=Cm(0.74)),
        _make_rule("Heading 1", "paragraph",
                   font_name="黑体", font_size=Pt(16),
                   bold=True, alignment=WD_ALIGN_PARAGRAPH.CENTER),
        _make_rule("Heading 2", "paragraph",
                   font_name="黑体", font_size=Pt(14),
                   bold=True, alignment=WD_ALIGN_PARAGRAPH.LEFT),
        _make_rule("Heading 3", "paragraph",
                   font_name="黑体", font_size=Pt(12),
                   bold=True, alignment=WD_ALIGN_PARAGRAPH.LEFT),
        _make_rule("page", "page",
                   margin_top=Cm(2.54), margin_bottom=Cm(2.54),
                   margin_left=Cm(3.18), margin_right=Cm(3.18)),
    ]
    return RuleSet(source=Source.STANDARD, rules=rules)
