import json
from paperfmt.models import FormatRule, RuleSet, FormatResult, Source

class TestFormatRule:
    def test_create_rule(self):
        rule = FormatRule(
            target="Normal",
            category="paragraph",
            properties={"font_size": 120000, "font_name": "宋体"},
            source=Source.TEMPLATE,
        )
        assert rule.target == "Normal"
        assert rule.category == "paragraph"
        assert rule.properties["font_size"] == 120000
        assert rule.source == Source.TEMPLATE

    def test_rule_equality(self):
        r1 = FormatRule("h1", "heading", {"size": 14}, Source.TEMPLATE)
        r2 = FormatRule("h1", "heading", {"size": 14}, Source.TEMPLATE)
        r3 = FormatRule("h1", "heading", {"size": 16}, Source.TEMPLATE)
        assert r1 == r2
        assert r1 != r3

    def test_rule_in_set(self):
        r1 = FormatRule("h1", "heading", {"size": 14}, Source.TEMPLATE)
        r2 = FormatRule("h1", "heading", {"size": 14}, Source.TEMPLATE)
        rules = {r1}
        assert r2 in rules
        assert len(rules) == 1

    def test_rule_as_dict_key(self):
        r = FormatRule("Normal", "paragraph", {"font": "Arial"}, Source.TEMPLATE)
        d = {r: "value"}
        assert d[r] == "value"

    def test_rule_target_empty_raises(self):
        import pytest
        with pytest.raises(ValueError, match="target"):
            FormatRule("", "paragraph", {}, Source.TEMPLATE)

    def test_rule_category_empty_raises(self):
        import pytest
        with pytest.raises(ValueError, match="category"):
            FormatRule("Normal", "", {}, Source.TEMPLATE)

class TestRuleSet:
    def test_empty_ruleset(self):
        rs = RuleSet(source=Source.TEMPLATE)
        assert rs.source == Source.TEMPLATE
        assert rs.rules == []

    def test_ruleset_with_rules(self):
        rule = FormatRule("Normal", "paragraph", {}, Source.TEMPLATE)
        rs = RuleSet(source=Source.TEMPLATE, rules=[rule])
        assert len(rs.rules) == 1

class TestFormatResult:
    def test_success_result(self):
        result = FormatResult(
            success=True,
            exit_code=0,
            output_path="/tmp/formatted.docx",
            applied_rules=10,
        )
        assert result.success is True
        assert result.exit_code == 0

    def test_result_to_json(self):
        result = FormatResult(
            success=True,
            exit_code=0,
            output_path="/tmp/formatted.docx",
            applied_rules=5,
            warnings=["第12段标题无法确定"],
            differences={"page": ["margin: 2.54cm -> 3.17cm"]},
        )
        d = json.loads(result.to_json())
        assert d["success"] is True
        assert d["applied_rules"] == 5
        assert len(d["warnings"]) == 1
        assert "page" in d["differences"]

    def test_failure_result(self):
        result = FormatResult(
            success=False,
            exit_code=2,
            output_path="",
        )
        assert result.success is False
        assert result.exit_code == 2

    def test_failure_result_to_json(self):
        result = FormatResult(
            success=False,
            exit_code=2,
            output_path="",
            unmatched_items=["段落3: 样式未匹配"],
            warnings=["文件可能已损坏"],
        )
        d = json.loads(result.to_json())
        assert d["success"] is False
        assert len(d["unmatched_items"]) == 1
        assert len(d["warnings"]) == 1
