from .models import FormatRule, RuleSet


def _rule_key(rule: FormatRule) -> str:
    return f"{rule.category}:{rule.target}"


def merge_rules(*rulesets: RuleSet) -> RuleSet:
    """Merge multiple RuleSets into one. Earlier arguments have higher priority."""
    merged: dict[str, FormatRule] = {}
    for ruleset in rulesets:
        for rule in ruleset.rules:
            key = _rule_key(rule)
            if key not in merged:
                merged[key] = rule
    if not rulesets:
        return RuleSet(source=None, rules=[])
    source = rulesets[0].source
    return RuleSet(source=source, rules=list(merged.values()))
