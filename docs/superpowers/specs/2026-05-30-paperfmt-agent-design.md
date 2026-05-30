# PaperFormat Agent Design Spec

## Overview

**PaperFormat** (CLI command: `paperfmt`) is an AI-powered Word (.docx) paper
formatting agent. It takes a target document and optionally a template .docx
file, applies formatting rules extracted from the template (or built-in
standards), and outputs a formatted document. Designed to be invoked by other
agents via CLI with deterministic I/O and no interactive prompts.

## Requirements

| Dimension | Choice |
|-----------|--------|
| Core function | Auto-format Word (.docx) papers |
| Format standards | APA, MLA, Chicago, Chinese academic standards, custom rules |
| Interface | CLI (designed for subprocess invocation by other agents) |
| LLM backend | DeepSeek API |
| Language | Python 3.11+ |

## Architecture

```
                          CLI (click)
                     paperfmt <target> [options]
                              |
          ┌───────────────────┼───────────────────┐
          v                   v                   v
   Template Analyzer    Built-in Standards    LLM Module
   (python-docx)        (predefined rules)    (DeepSeek API)
          │                   │                   │
          └───────────────────┼───────────────────┘
                              v
                       Rule Engine
                    (merge + priority)
                              │
                              v
                      Format Executor
                      (python-docx)
                              │
                              v
                        Output .docx
```

### Components

1. **CLI Entry** (`click`): parses args, dispatches sub-modules, handles exit
   codes
2. **Template Analyzer**: reads template .docx, extracts all styles (fonts,
   paragraphs, page layout) into a rule set
3. **Built-in Standards**: pre-packaged rule files for APA7, MLA9, Chicago,
   Chinese thesis format; stored as .docx reference templates or JSON rules
4. **LLM Module** (DeepSeek): invoked only when structural understanding is
   needed — heading level detection, caption identification, citation block
   location, and parsing user-supplied natural language format requests
5. **Rule Engine**: merges rules from all sources with clear priority:
   user-explicit > template > built-in standard > LLM suggestion
6. **Format Executor** (python-docx): applies merged rules to the target
   document, producing the output file

## CLI Interface Design

Designed for agent-to-agent calls — no interactive prompts, structured exit
codes, optional JSON output.

```
paperfmt [OPTIONS] TARGET.docx

Options:
  --template FILE.docx    Reference template to extract formatting from
  --standard NAME         Built-in standard: apa7, mla9, chicago, cn-thesis
  -o, --output FILE.docx  Output path (default: TARGET_formatted.docx)
  --json                  Output structured JSON to stdout
  --dry-run               Analyze and report differences only, do not modify
  --accept-all            Accept all tracked changes before formatting
  --clean                 Remove extra blank paragraphs and whitespace
  --help                  Show help
```

### Exit Codes

| Code | Meaning |
|------|---------|
| 0 | Success |
| 1 | Formatting rules partially applied (some items unmatched) |
| 2 | File error (cannot open, damaged, unsupported format) |
| 3 | LLM unavailable (degraded to rule-only mode) |

### JSON Output Format

```json
{
  "success": true,
  "exit_code": 0,
  "output_path": "formatted.docx",
  "applied_rules": 47,
  "unmatched_items": [],
  "warnings": [
    "Heading level for paragraph 12 could not be determined"
  ],
  "differences": {
    "page": ["margin: 2.54cm -> 3.17cm"],
    "fonts": 12,
    "paragraphs": 23
  }
}
```

### Python API (for direct import)

```python
from paperfmt import format_document, analyze_document

# Format
result = format_document(
    target="paper.docx",
    template="template.docx",
    output="formatted.docx",
)

# Analyze only
diff = analyze_document(target="paper.docx", template="template.docx")
```

## Formatting Capabilities

| Category | Items | Extraction Method |
|----------|-------|------------------|
| Page | Margins, size, columns, headers/footers | python-docx (template) |
| Font & Paragraph | Font face/size/color, line spacing, before/after spacing, first-line indent, alignment | python-docx style extraction |
| Headings | Heading 1–9 numbering, font, spacing | Style extraction + LLM for unmarked headings |
| Lists | Ordered/unordered indent, bullet style | Style extraction |
| Captions | Table/Figure caption position and format | LLM identification + style application |
| Table of Contents | Auto-generate/update from heading hierarchy | python-docx native |

### When LLM is Used

- Detecting headings not marked with Word heading styles
- Identifying figure/table captions in body text
- Locating citation/reference blocks
- Parsing user natural language requests (e.g., custom format descriptions)

### When LLM is NOT Used

All deterministic operations: page setup, font application, paragraph spacing,
style-based formatting, TOC generation.

## Error Handling

| Scenario | Behavior |
|----------|----------|
| .docx corrupted or unopenable | Exit code 2, error on stderr |
| Template/target format mismatch | Best-effort matching; unmatched items in JSON report |
| Document contains tracked changes | `--accept-all` accepts all revisions first |
| Tables, images, equations | Content preserved; position and captions adjusted |
| Empty paragraphs/excess whitespace | `--clean` removes them |
| Style conflict | Priority: explicit > template > standard > LLM |
| DeepSeek API unavailable | Degrade to rule-only; exit code 3 with warning |

## Tech Stack

| Component | Choice |
|-----------|--------|
| Document processing | `python-docx` |
| CLI framework | `click` |
| LLM calls | `openai` SDK (DeepSeek-compatible endpoint) |
| Testing | `pytest` |
| Packaging | `pyproject.toml` (PEP 621), `pip install paperfmt` |

## Testing Strategy

### Test Fixtures

- Pre-built test .docx files with known formatting
- Reference template .docx with explicit styles
- Expected output .docx for golden-file comparison

### Test Categories

1. **Template extraction tests**: verify styles are correctly read from template
2. **Format application tests**: apply rules to source, compare with expected output paragraph by paragraph
3. **LLM integration tests**: mock DeepSeek responses, verify structural recognition
4. **CLI integration tests**: invoke `paperfmt` with various flag combinations
5. **Error handling tests**: damaged files, missing templates, API errors

### Test Runner

```bash
pytest tests/
```

## Scope Boundaries

### In Scope

- .docx format only
- Structural formatting (not content editing or grammar checking)
- Template-based and standard-based formatting
- CLI interface suitable for subprocess invocation by other agents

### Out of Scope (v1)

- .pdf, .odt, LaTeX formats
- Content rewriting or grammar checking
- Collaborative editing / track changes generation
- GUI or web interface
