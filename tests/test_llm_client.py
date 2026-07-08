"""Tests for the LLM client integration (mock-based)."""

import pytest
from unittest.mock import Mock, patch
from src.llm_client import LLMClient, LLMClientError


class TestLLMClientParsing:
    """Test the response parsing logic with mock data."""

    @pytest.fixture
    def client(self):
        return LLMClient(api_key="test-key", base_url="https://test.com/v1")

    def test_parse_valid_json(self, client):
        content = '{"match_score": 85, "detailed_scores": {"technical_stack": 80, "project_experience": 90, "soft_skills": 75}, "strengths": ["Good"], "weaknesses": ["Bad"], "suggestions": ["Fix"], "summary": "OK"}'
        result = client._parse_response(content)
        assert result.match_score == 85
        assert result.detailed_scores.technical_stack == 80

    def test_parse_json_with_extra_text(self, client):
        content = 'Here is the analysis:\n{"match_score": 70, "detailed_scores": {"technical_stack": 70, "project_experience": 70, "soft_skills": 70}, "strengths": ["A"], "weaknesses": ["B"], "suggestions": ["C"], "summary": "D"}\nEnd'
        result = client._parse_response(content)
        assert result.match_score == 70

    def test_parse_no_json_raises(self, client):
        with pytest.raises(LLMClientError):
            client._parse_response("This is not JSON at all")

    def test_parse_invalid_json_raises(self, client):
        with pytest.raises(LLMClientError):
            client._parse_response("{invalid json}")

    def test_parse_minimal_valid(self, client):
        content = '{"match_score": 50, "detailed_scores": {"technical_stack": 50, "project_experience": 50, "soft_skills": 50}, "strengths": [], "weaknesses": [], "suggestions": [], "summary": ""}'
        result = client._parse_response(content)
        assert result.match_score == 50
        assert result.strengths == []
