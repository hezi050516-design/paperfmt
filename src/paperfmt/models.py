from __future__ import annotations
from dataclasses import dataclass, field, asdict
from enum import Enum
import json


class Source(Enum):
    EXPLICIT = "explicit"
    TEMPLATE = "template"
    STANDARD = "standard"
    LLM = "llm"


@dataclass(frozen=True)
class FormatRule:
    target: str
    category: str
    properties: dict[str, object]
    source: Source

    def __post_init__(self):
        if not self.target.strip():
            raise ValueError("target must be a non-empty string")
        if not self.category.strip():
            raise ValueError("category must be a non-empty string")

    def __hash__(self):
        return hash((self.target, self.category, frozenset(self.properties.items())))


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
    differences: dict[str, object] = field(default_factory=dict)

    def to_json(self, indent: int = 2) -> str:
        return json.dumps(asdict(self), ensure_ascii=False, indent=indent)
