from dataclasses import dataclass, field
from enum import Enum
import json


class Source(Enum):
    EXPLICIT = "explicit"
    TEMPLATE = "template"
    STANDARD = "standard"
    LLM = "llm"


@dataclass
class FormatRule:
    target: str
    category: str
    properties: dict
    source: Source

    def __hash__(self):
        return hash((self.target, self.category, str(self.properties)))


@dataclass
class RuleSet:
    source: Source
    rules: list[FormatRule] = field(default_factory=list)


@dataclass
class FormatResult:
    success: bool
    exit_code: int
    output_path: str
    applied_rules: int = 0
    unmatched_items: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    differences: dict = field(default_factory=dict)

    def to_json(self) -> str:
        return json.dumps({
            "success": self.success,
            "exit_code": self.exit_code,
            "output_path": self.output_path,
            "applied_rules": self.applied_rules,
            "unmatched_items": self.unmatched_items,
            "warnings": self.warnings,
            "differences": self.differences,
        }, ensure_ascii=False, indent=2)
