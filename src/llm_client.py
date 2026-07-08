"""
LLM API Client

Handles communication with OpenAI-compatible LLM APIs.
Supports configurable models, base URLs, and robust error handling.
"""

import json
import logging
from typing import List, Dict, Optional

from openai import OpenAI, APIError, RateLimitError, APITimeoutError

from src.models import MatchResult

logger = logging.getLogger(__name__)


class LLMClientError(Exception):
    """Base exception for LLM client errors."""
    pass


class LLMClient:
    """Client for interacting with OpenAI-compatible LLM APIs."""

    def __init__(
        self,
        api_key: str,
        base_url: str = "https://api.openai.com/v1",
        model: str = "gpt-4o-mini",
        temperature: float = 0.3,
        request_timeout: int = 60,
    ):
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.temperature = temperature
        self.request_timeout = request_timeout
        self._client = OpenAI(api_key=api_key, base_url=self.base_url)

    def analyze(self, messages: List[Dict[str, str]]) -> MatchResult:
        """
        Send messages to the LLM and parse the structured response.

        Args:
            messages: OpenAI-format messages list from prompt_engine.build_analysis_messages()

        Returns:
            A parsed MatchResult object

        Raises:
            LLMClientError: On API errors, timeouts, or parsing failures
        """
        try:
            logger.info(
                "Sending request to %s with model %s (temperature=%.1f)",
                self.base_url, self.model, self.temperature
            )

            response = self._client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=self.temperature,
                response_format={"type": "json_object"},
                timeout=self.request_timeout,
            )

            content = response.choices[0].message.content
            if not content:
                raise LLMClientError("Empty response from LLM")

            return self._parse_response(content)

        except RateLimitError as e:
            logger.error("Rate limit exceeded: %s", e)
            raise LLMClientError("API rate limit exceeded. Please wait and try again.") from e
        except APITimeoutError as e:
            logger.error("Request timed out: %s", e)
            raise LLMClientError("Request timed out. Please check your network and try again.") from e
        except APIError as e:
            logger.error("API error: %s", e)
            raise LLMClientError(f"API error: {e}") from e
        except json.JSONDecodeError as e:
            logger.error("JSON parsing failed: %s", e)
            raise LLMClientError(f"Failed to parse LLM response: {e}") from e
        except Exception as e:
            logger.exception("Unexpected error during LLM analysis")
            raise LLMClientError(f"Analysis failed: {e}") from e

    def is_available(self) -> bool:
        """Quick health check — verify the API is reachable with current credentials."""
        try:
            self._client.models.list()
            return True
        except Exception:
            return False

    def _parse_response(self, content: str) -> MatchResult:
        """
        Parse the LLM response text into a MatchResult.

        Implements a fallback strategy:
            1. Direct JSON parsing
            2. Regex extraction of JSON object
            3. Validation against MatchResult schema

        Args:
            content: Raw response text from the LLM

        Returns:
            Validated MatchResult instance
        """
        # Attempt 1: Direct parse
        try:
            data = json.loads(content)
        except json.JSONDecodeError:
            # Attempt 2: Extract JSON via regex
            import re
            match = re.search(r'\{.*\}', content, re.DOTALL)
            if not match:
                raise LLMClientError("No JSON object found in LLM response")
            data = json.loads(match.group())

        return MatchResult(**data)

    def update_settings(self, **kwargs):
        """Dynamically update client settings (model, temperature, etc.)."""
        if "model" in kwargs:
            self.model = kwargs["model"]
        if "temperature" in kwargs:
            self.temperature = kwargs["temperature"]
        if "base_url" in kwargs:
            self.base_url = kwargs["base_url"].rstrip("/")
            self._client = OpenAI(api_key=self.api_key, base_url=self.base_url)
