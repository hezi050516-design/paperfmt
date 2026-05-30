import pytest
from pathlib import Path

TEST_DIR = Path(__file__).parent

@pytest.fixture
def sample_docx(tmp_path):
    """Create a minimal .docx and return its path."""
    from docx import Document
    doc = Document()
    doc.add_paragraph("测试段落", style="Normal")
    heading = doc.add_paragraph("第一章 绪论", style="Heading 1")
    body = doc.add_paragraph("这是正文内容。这是正文内容。这是正文内容。")
    path = tmp_path / "sample.docx"
    doc.save(str(path))
    return str(path)

@pytest.fixture
def template_docx(tmp_path):
    """Create a template .docx with specific formatting and return its path."""
    from docx import Document
    from docx.shared import Pt, Cm
    doc = Document()
    # Configure Normal style
    normal_style = doc.styles["Normal"]
    normal_style.font.name = "宋体"
    normal_style.font.size = Pt(12)
    pf = normal_style.paragraph_format
    pf.line_spacing = 1.5
    pf.first_line_indent = Cm(0.74)

    # Configure Heading 1
    h1_style = doc.styles["Heading 1"]
    h1_style.font.name = "黑体"
    h1_style.font.size = Pt(16)

    # Set page margins
    for section in doc.sections:
        section.top_margin = Cm(2.54)
        section.bottom_margin = Cm(2.54)
        section.left_margin = Cm(3.18)
        section.right_margin = Cm(3.18)

    path = tmp_path / "template.docx"
    doc.save(str(path))
    return str(path)
