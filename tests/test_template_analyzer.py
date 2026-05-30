import pytest
from docx.shared import Pt
from paperfmt.template_analyzer import extract_styles
from paperfmt.models import Source


class TestExtractStyles:
    def test_extract_paragraph_style(self, template_docx):
        ruleset = extract_styles(template_docx)
        assert ruleset.source == Source.TEMPLATE
        normal_rules = [r for r in ruleset.rules if r.target == "Normal"]
        assert len(normal_rules) == 1
        props = normal_rules[0].properties
        assert props["font_name"] == "宋体"
        assert props["font_size"] == Pt(12)

    def test_extract_heading_style(self, template_docx):
        ruleset = extract_styles(template_docx)
        h1_rules = [r for r in ruleset.rules if r.target == "Heading 1"]
        assert len(h1_rules) == 1
        props = h1_rules[0].properties
        assert props["font_name"] == "黑体"

    def test_extract_page_layout(self, template_docx):
        ruleset = extract_styles(template_docx)
        page_rules = [r for r in ruleset.rules if r.category == "page"]
        assert len(page_rules) >= 1
        props = page_rules[0].properties
        assert "margin_top" in props
        assert "margin_left" in props

    def test_extract_from_empty_docx(self, tmp_path):
        from docx import Document
        doc = Document()
        path = tmp_path / "empty.docx"
        doc.save(str(path))
        ruleset = extract_styles(str(path))
        normal_rules = [r for r in ruleset.rules if r.target == "Normal"]
        assert len(normal_rules) == 1

    def test_extract_nonexistent_file(self):
        with pytest.raises(Exception):
            extract_styles("nonexistent_file.docx")
