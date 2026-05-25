"""Core infrastructure: LLM client, WebSocket manager, logging."""

from core.llm import LLMAgent
from core.websocket import ConnectionManager

__all__ = ["LLMAgent", "ConnectionManager"]
