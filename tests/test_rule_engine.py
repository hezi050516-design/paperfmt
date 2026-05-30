from paperfmt.models import FormatRule, RuleSet, Source
from paperfmt.rule_engine import merge_rules


class TestMergeRules:
    def test_merge_single_ruleset(self):
        rule = FormatRule("Normal", "paragraph", {"font_size": 12}, Source.TEMPLATE)
        rs = RuleSet(source=Source.TEMPLATE, rules=[rule])
        result = merge_rules(rs)
        assert len(result.rules) == 1
        assert result.rules[0].target == "Normal"

    def test_merge_two_rulesets_same_target(self):
        r1 = FormatRule("Normal", "paragraph", {"font_size": 14}, Source.EXPLICIT)
        r2 = FormatRule("Normal", "paragraph", {"font_size": 12}, Source.TEMPLATE)
        result = merge_rules(
            RuleSet(source=Source.EXPLICIT, rules=[r1]),
            RuleSet(source=Source.TEMPLATE, rules=[r2]),
        )
        assert len(result.rules) == 1
        assert result.rules[0].properties["font_size"] == 14
        assert result.rules[0].source == Source.EXPLICIT

    def test_merge_two_rulesets_different_targets(self):
        r1 = FormatRule("Heading 1", "heading", {"font_size": 16}, Source.TEMPLATE)
        r2 = FormatRule("Normal", "paragraph", {"font_size": 12}, Source.TEMPLATE)
        result = merge_rules(
            RuleSet(source=Source.TEMPLATE, rules=[r1]),
            RuleSet(source=Source.TEMPLATE, rules=[r2]),
        )
        assert len(result.rules) == 2

    def test_merge_empty_rulesets(self):
        result = merge_rules(
            RuleSet(source=Source.TEMPLATE),
            RuleSet(source=Source.STANDARD),
        )
        assert result.rules == []

    def test_priority_order_explicit_over_all(self):
        r_explicit = FormatRule("Normal", "paragraph", {"font_name": "SimHei"}, Source.EXPLICIT)
        r_template = FormatRule("Normal", "paragraph", {"font_name": "SimSun"}, Source.TEMPLATE)
        r_standard = FormatRule("Normal", "paragraph", {"font_name": "Times"}, Source.STANDARD)
        r_llm = FormatRule("Normal", "paragraph", {"font_name": "Arial"}, Source.LLM)
        result = merge_rules(
            RuleSet(source=Source.EXPLICIT, rules=[r_explicit]),
            RuleSet(source=Source.TEMPLATE, rules=[r_template]),
            RuleSet(source=Source.STANDARD, rules=[r_standard]),
            RuleSet(source=Source.LLM, rules=[r_llm]),
        )
        assert len(result.rules) == 1
        assert result.rules[0].properties["font_name"] == "SimHei"
