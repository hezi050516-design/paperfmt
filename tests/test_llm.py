import os
from unittest.mock import patch, MagicMock
from paperfmt.models import FormatRule, RuleSet, Source
from paperfmt.llm import analyze_structure, identify_headings


class TestLLMAnalyze:
    def test_identify_headings_with_mock(self, monkeypatch):
        monkeypatch.setenv("DEEPSEEK_API_KEY", "test-key")
        mock_response = MagicMock()
        mock_response.choices = [
            MagicMock(message=MagicMock(
                content='{"headings": [{"paragraph_index": 0, "level": 1}, {"paragraph_index": 3, "level": 1}]}'))
        ]
        with patch("openai.OpenAI") as mock_client:
            mock_client.return_value.chat.completions.create.return_value = mock_response
            result = identify_headings(["第一章 绪论", "正文内容", "正文内容", "第二章 方法"], mock_client.return_value)
        assert len(result) == 2
        assert result[0]["paragraph_index"] == 0
        assert result[0]["level"] == 1

    def test_identify_headings_empty(self, monkeypatch):
        monkeypatch.setenv("DEEPSEEK_API_KEY", "test-key")
        mock_response = MagicMock()
        mock_response.choices = [
            MagicMock(message=MagicMock(content='{"headings": []}'))
        ]
        with patch("openai.OpenAI") as mock_client:
            mock_client.return_value.chat.completions.create.return_value = mock_response
            result = identify_headings(["just some text"], mock_client.return_value)
        assert result == []

    def test_analyze_structure_returns_ruleset(self, monkeypatch):
        monkeypatch.setenv("DEEPSEEK_API_KEY", "test-key")
        mock_response = MagicMock()
        mock_response.choices = [
            MagicMock(message=MagicMock(
                content='{"headings": [{"paragraph_index": 0, "level": 1}]}'))
        ]
        para_texts = ["第一章 绪论", "正文内容"]
        with patch("openai.OpenAI") as mock_client:
            mock_client.return_value.chat.completions.create.return_value = mock_response
            ruleset = analyze_structure(para_texts, mock_client.return_value)
        assert isinstance(ruleset, RuleSet)
        assert ruleset.source == Source.LLM
        assert len(ruleset.rules) > 0

    def test_analyze_structure_without_headings(self, monkeypatch):
        monkeypatch.setenv("DEEPSEEK_API_KEY", "test-key")
        mock_response = MagicMock()
        mock_response.choices = [
            MagicMock(message=MagicMock(content='{"headings": []}'))
        ]
        with patch("openai.OpenAI") as mock_client:
            mock_client.return_value.chat.completions.create.return_value = mock_response
            ruleset = analyze_structure(["just text"], mock_client.return_value)
        assert len(ruleset.rules) == 0
