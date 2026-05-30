import pytest
from paperfmt.standards import get_standard, list_standards
from paperfmt.models import Source


class TestStandards:
    def test_get_apa7(self):
        ruleset = get_standard("apa7")
        assert ruleset.source == Source.STANDARD
        assert len(ruleset.rules) > 0

    def test_get_mla9(self):
        ruleset = get_standard("mla9")
        assert ruleset.source == Source.STANDARD

    def test_get_cn_thesis(self):
        ruleset = get_standard("cn-thesis")
        assert ruleset.source == Source.STANDARD

    def test_get_chicago(self):
        ruleset = get_standard("chicago")
        assert ruleset.source == Source.STANDARD

    def test_get_unknown_standard(self):
        with pytest.raises(ValueError, match="Unknown standard"):
            get_standard("nonexistent")

    def test_list_standards(self):
        names = list_standards()
        assert "apa7" in names
        assert "mla9" in names
        assert "cn-thesis" in names
        assert "chicago" in names

    def test_apa7_has_expected_rules(self):
        ruleset = get_standard("apa7")
        targets = {r.target for r in ruleset.rules}
        assert "Normal" in targets
        assert "Heading 1" in targets
        page_rules = [r for r in ruleset.rules if r.category == "page"]
        assert len(page_rules) >= 1
