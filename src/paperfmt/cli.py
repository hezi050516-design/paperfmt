import json
import sys
from pathlib import Path

import click

from .executor import format_document
from .standards import list_standards, get_standard
from .template_analyzer import extract_styles
from .rule_engine import merge_rules
from .models import FormatResult


@click.command()
@click.argument("target", type=click.Path(exists=True))
@click.option("--template", type=click.Path(exists=True),
              help="Reference template .docx")
@click.option("--standard", type=str,
              help=f"Built-in standard: {', '.join(list_standards())}")
@click.option("-o", "--output", type=click.Path(),
              help="Output path (default: TARGET_formatted.docx)")
@click.option("--json", "json_output", is_flag=True,
              help="Output structured JSON to stdout")
@click.option("--dry-run", is_flag=True,
              help="Analyze and report differences only")
@click.option("--accept-all", is_flag=True,
              help="Accept all tracked changes before formatting")
@click.option("--clean", is_flag=True,
              help="Remove extra blank paragraphs and whitespace")
@click.option("--api-key", type=str, default=None,
              help="DeepSeek API key for LLM structure recognition")
def main(target, template, standard, output, json_output, dry_run, accept_all, clean, api_key):
    """Format Word (.docx) papers using templates or built-in standards."""
    if not target.endswith(".docx"):
        _fail(2, "Target must be a .docx file", json_output)

    if not template and not standard:
        _fail(2, "Either --template or --standard is required", json_output)

    if template and standard:
        template_ruleset = extract_styles(template)
        try:
            standard_ruleset = get_standard(standard)
        except ValueError as e:
            _fail(2, str(e), json_output)
        merged = merge_rules(template_ruleset, standard_ruleset)
        result = _format_with_ruleset(target, merged, output, dry_run, clean, accept_all, api_key)
    elif template:
        ruleset = extract_styles(template)
        result = _format_with_ruleset(target, ruleset, output, dry_run, clean, accept_all, api_key)
    else:
        try:
            ruleset = get_standard(standard)
        except ValueError as e:
            _fail(2, str(e), json_output)
        result = _format_with_ruleset(target, ruleset, output, dry_run, clean, accept_all, api_key)

    if json_output:
        click.echo(result.to_json())
    sys.exit(result.exit_code)


def _format_with_ruleset(target, ruleset, output, dry_run, clean=False, accept_all=False, api_key=None):
    from .executor import apply_rules, clean_blank_paragraphs, accept_all_changes
    from docx import Document

    if output is None:
        p = Path(target)
        output = str(p.parent / f"{p.stem}_formatted.docx")

    if dry_run:
        return FormatResult(success=True, exit_code=0, output_path="",
                            differences={"rules_in_set": len(ruleset.rules)},
                            warnings=["Dry-run: no modifications made"])

    doc = Document(target)
    if accept_all:
        accept_all_changes(doc)
    if clean:
        clean_blank_paragraphs(doc)
    doc.save(target)
    warnings = apply_rules(target, ruleset, output, api_key=api_key)
    return FormatResult(
        success=len(warnings) == 0,
        exit_code=1 if warnings else 0,
        output_path=output,
        applied_rules=len(ruleset.rules),
        warnings=warnings,
    )


def _fail(code, message, json_output):
    if json_output:
        click.echo(json.dumps({
            "success": False, "exit_code": code, "output_path": "",
            "applied_rules": 0, "unmatched_items": [], "warnings": [message],
            "differences": {},
        }, ensure_ascii=False))
    else:
        click.echo(message, err=True)
    sys.exit(code)


if __name__ == "__main__":
    main()
