"""Tests for the prompt engine module."""

import json
import pytest
from src.prompt_engine import (
    build_analysis_messages,
    get_technique_summary,
    FEW_SHOT_EXAMPLES,
    SYSTEM_PROMPT_V3,
    OUTPUT_FORMAT_TEMPLATE,
)


class TestBuildAnalysisMessages:
    """Test the core message-building function."""

    @pytest.fixture
    def messages(self):
        return build_analysis_messages(
            jd_text="Test JD content",
            resume_text="Test resume content",
        )

    def test_returns_list(self, messages):
        assert isinstance(messages, list)

    def test_starts_with_system_message(self, messages):
        assert messages[0]["role"] == "system"
        assert messages[0]["content"] == SYSTEM_PROMPT_V3

    def test_includes_few_shot_examples(self, messages):
        # Each example adds 2 messages (user + assistant)
        expected_pairs = len(FEW_SHOT_EXAMPLES) * 2
        assert len(messages) == 1 + expected_pairs + 1  # system + examples + final user

    def test_few_shot_example_format(self, messages):
        # Check first few-shot user message
        example_msg = messages[1]
        assert example_msg["role"] == "user"
        assert "【Job Description】" in example_msg["content"]

    def test_few_shot_assistant_format(self, messages):
        # Check first few-shot assistant message
        example_msg = messages[2]
        assert example_msg["role"] == "assistant"
        # Should contain JSON-like content
        content = example_msg["content"]
        assert "match_score" in content

    def test_final_message_contains_user_input(self, messages):
        final_msg = messages[-1]
        assert final_msg["role"] == "user"
        assert "Test JD content" in final_msg["content"]
        assert "Test resume content" in final_msg["content"]

    def test_final_message_contains_format_template(self, messages):
        final_msg = messages[-1]
        assert "match_score" in final_msg["content"]
        assert "strengths" in final_msg["content"]

    def test_non_empty_input(self):
        msgs = build_analysis_messages("A", "B")
        assert len(msgs) > 0


class TestGetTechniqueSummary:
    """Test the technique summary function."""

    def test_returns_dict_with_required_keys(self):
        summary = get_technique_summary()
        assert "techniques" in summary
        assert "design_rationale" in summary
        assert "changelog" in summary

    def test_techniques_is_list_of_strings(self):
        summary = get_technique_summary()
        assert isinstance(summary["techniques"], list)
        assert all(isinstance(t, str) for t in summary["techniques"])

    def test_changelog_has_version_entries(self):
        summary = get_technique_summary()
        for entry in summary["changelog"]:
            assert "version" in entry
            assert "changes" in entry


class TestFewShotExamples:
    """Validate the few-shot example data."""

    def test_all_examples_have_required_fields(self):
        for example in FEW_SHOT_EXAMPLES:
            assert "jd" in example
            assert "resume" in example
            assert "analysis" in example

    def test_all_analyses_have_required_fields(self):
        for example in FEW_SHOT_EXAMPLES:
            a = example["analysis"]
            assert "match_score" in a
            assert "detailed_scores" in a
            assert "strengths" in a
            assert "weaknesses" in a
            assert "suggestions" in a

    def test_match_scores_in_range(self):
        for example in FEW_SHOT_EXAMPLES:
            assert 0 <= example["analysis"]["match_score"] <= 100

    def test_dimension_scores_in_range(self):
        for example in FEW_SHOT_EXAMPLES:
            for dim_name, dim_value in example["analysis"]["detailed_scores"].items():
                assert 0 <= dim_value <= 100, f"{dim_name} score {dim_value} out of range"

    def test_all_examples_serializable(self):
        for example in FEW_SHOT_EXAMPLES:
            json.dumps(example)  # should not raise
