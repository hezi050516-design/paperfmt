import json
import subprocess
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).parent.parent


class TestCLI:
    def run_cmd(self, *args):
        result = subprocess.run(
            [sys.executable, "-m", "paperfmt.cli"] + list(args),
            capture_output=True, text=True, cwd=str(PROJECT_ROOT),
        )
        return result

    def test_help(self):
        result = self.run_cmd("--help")
        assert result.returncode == 0
        assert "paperfmt" in result.stdout

    def test_file_not_found(self):
        result = self.run_cmd("nonexistent.docx", "--standard", "apa7")
        assert result.returncode != 0

    def test_invalid_standard(self):
        result = self.run_cmd("nonexistent.docx", "--standard", "bogus")
        assert result.returncode != 0

    def test_format_with_standard(self, sample_docx, tmp_path):
        result = self.run_cmd(
            sample_docx,
            "--standard", "apa7",
            "-o", str(tmp_path / "out.docx"),
        )
        assert result.returncode in (0, 1)

    def test_format_returns_json(self, sample_docx, tmp_path):
        result = self.run_cmd(
            sample_docx,
            "--standard", "apa7",
            "--json",
            "-o", str(tmp_path / "out.docx"),
        )
        assert result.returncode in (0, 1)
        data = json.loads(result.stdout)
        assert "success" in data
        assert "applied_rules" in data


class TestCLIFull:
    def _run(self, *args):
        result = subprocess.run(
            [sys.executable, "-m", "paperfmt.cli"] + list(args),
            capture_output=True, text=True,
        )
        return result

    def test_template_formatting(self, sample_docx, template_docx, tmp_path):
        output = str(tmp_path / "out.docx")
        result = self._run(
            sample_docx,
            "--template", template_docx,
            "-o", output,
        )
        assert result.returncode in (0, 1)
        assert Path(output).exists()

    def test_dry_run(self, sample_docx, template_docx):
        result = self._run(
            sample_docx,
            "--template", template_docx,
            "--dry-run",
            "--json",
        )
        assert result.returncode == 0

    def test_both_template_and_standard(self, sample_docx, template_docx, tmp_path):
        result = self._run(
            sample_docx,
            "--template", template_docx,
            "--standard", "apa7",
            "-o", str(tmp_path / "out.docx"),
            "--json",
        )
        assert result.returncode in (0, 1)
