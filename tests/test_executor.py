from docx import Document
from docx.shared import Pt, Cm
from paperfmt.models import FormatRule, RuleSet, Source
from paperfmt.executor import apply_rules


class TestApplyRules:
    def test_apply_font_size(self, sample_docx, tmp_path):
        rule = FormatRule("Normal", "paragraph", {"font_size": Pt(18)}, Source.TEMPLATE)
        ruleset = RuleSet(source=Source.TEMPLATE, rules=[rule])
        output = str(tmp_path / "formatted.docx")
        warnings = apply_rules(sample_docx, ruleset, output)
        doc = Document(output)
        for para in doc.paragraphs:
            for run in para.runs:
                assert run.font.size == Pt(18)
        assert warnings == []

    def test_apply_font_name(self, sample_docx, tmp_path):
        rule = FormatRule("Normal", "paragraph", {"font_name": "SimHei"}, Source.TEMPLATE)
        ruleset = RuleSet(source=Source.TEMPLATE, rules=[rule])
        output = str(tmp_path / "formatted.docx")
        apply_rules(sample_docx, ruleset, output)
        doc = Document(output)
        for para in doc.paragraphs:
            for run in para.runs:
                assert run.font.name == "SimHei"

    def test_apply_page_margins(self, sample_docx, tmp_path):
        rule = FormatRule("page", "page", {
            "margin_top": Cm(3.0),
            "margin_left": Cm(3.5),
        }, Source.TEMPLATE)
        ruleset = RuleSet(source=Source.TEMPLATE, rules=[rule])
        output = str(tmp_path / "formatted.docx")
        apply_rules(sample_docx, ruleset, output)
        doc = Document(output)
        for section in doc.sections:
            assert abs(section.top_margin - Cm(3.0)) < 200
            assert abs(section.left_margin - Cm(3.5)) < 200

    def test_apply_bold(self, sample_docx, tmp_path):
        rule = FormatRule("Normal", "paragraph", {"bold": True}, Source.TEMPLATE)
        ruleset = RuleSet(source=Source.TEMPLATE, rules=[rule])
        output = str(tmp_path / "formatted.docx")
        apply_rules(sample_docx, ruleset, output)
        doc = Document(output)
        for para in doc.paragraphs:
            for run in para.runs:
                assert run.font.bold is True

    def test_apply_line_spacing(self, sample_docx, tmp_path):
        rule = FormatRule("Normal", "paragraph", {"line_spacing": 2.0}, Source.TEMPLATE)
        ruleset = RuleSet(source=Source.TEMPLATE, rules=[rule])
        output = str(tmp_path / "formatted.docx")
        apply_rules(sample_docx, ruleset, output)
        doc = Document(output)
        for para in doc.paragraphs:
            assert para.paragraph_format.line_spacing == 2.0
