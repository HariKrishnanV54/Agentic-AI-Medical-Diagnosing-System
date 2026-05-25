"""LLM client wrapper for OpenAI/LangChain."""

from __future__ import annotations

import logging
from typing import Optional

from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI

from config import OPENAI_API_KEY

logger = logging.getLogger(__name__)


class LLMAgent:
    """Wrapper around ChatOpenAI for invoking prompts."""

    def __init__(self, api_key: Optional[str] = None):
        self.llm = ChatOpenAI(
            model="gpt-4o",
            temperature=0,
            api_key=api_key or OPENAI_API_KEY,
        )

    def invoke(self, prompt: ChatPromptTemplate, **kwargs) -> str:
        messages = prompt.format_messages(**kwargs)
        try:
            response = self.llm.invoke(messages)
            return response.content
        except Exception as e:
            logger.exception("LLM invocation failed")
            return f"Error generating response: {e}"
