from pathlib import Path
from paperfmt.executor import format_document, apply_rules, analyze_document
from paperfmt.models import FormatRule, RuleSet, Source


class TestErrorHandling:
    def test_corrupt_docx_returns_error(self, tmp_path):
        corrupt = tmp_path / "corrupt.docx"
        corrupt.write_text("not a real docx file")
        result = format_document(target=str(corrupt), template=None, output=None)
        assert result.success is False
        assert result.exit_code == 2
        assert len(result.warnings) > 0

    def test_file_not_found(self, tmp_path):
        result = format_document(
            target=str(tmp_path / "nonexistent.docx"),
            template=None,
        )
        assert result.success is False
        assert result.exit_code == 2

    def test_empty_document(self, tmp_path):
        from docx import Document
        doc = Document()
        empty_path = tmp_path / "empty.docx"
        doc.save(str(empty_path))
        rule = FormatRule("Normal", "paragraph", {"font_name": "Arial"}, Source.TEMPLATE)
        ruleset = RuleSet(source=Source.TEMPLATE, rules=[rule])
        output = str(tmp_path / "out.docx")
        warnings = apply_rules(str(empty_path), ruleset, output)
        assert Path(output).exists()

    def test_rule_with_no_runs(self, tmp_path):
        from docx import Document
        doc = Document()
        doc.add_paragraph("")
        path = tmp_path / "empty_para.docx"
        doc.save(str(path))
        rule = FormatRule("Normal", "paragraph", {"font_name": "Arial"}, Source.TEMPLATE)
        ruleset = RuleSet(source=Source.TEMPLATE, rules=[rule])
        output = str(tmp_path / "out.docx")
        warnings = apply_rules(str(path), ruleset, output)
        assert Path(output).exists()
        assert warnings == []

    def test_format_with_both_template_and_standard(self, sample_docx, template_docx, tmp_path):
        from paperfmt.template_analyzer import extract_styles
        from paperfmt.standards import get_standard
        from paperfmt.rule_engine import merge_rules
        from paperfmt.executor import apply_rules

        t_rules = extract_styles(template_docx)
        s_rules = get_standard("apa7")
        merged = merge_rules(t_rules, s_rules)
        output = str(tmp_path / "merged.docx")
        warnings = apply_rules(sample_docx, merged, output)
        assert Path(output).exists()
        assert warnings == []

    def test_analyze_document_dry_run(self, sample_docx, template_docx):
        result = analyze_document(sample_docx, template_docx)
        assert result.success is True
        assert result.exit_code == 0
