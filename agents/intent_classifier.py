"""Intent classifier: routes user messages to symptom consultation or patient education."""

from __future__ import annotations

import logging
from typing import Literal

from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser

from core.llm import LLMAgent

logger = logging.getLogger(__name__)

IntentType = Literal["symptom_consultation", "patient_education"]

_INTENT_SYSTEM = """You are an intent classifier for a doctor assistant chatbot.

Given the conversation history and the user's latest message, classify the user's intent into exactly one category:

- symptom_consultation: The user is describing their own symptoms, how they feel, when it started, or wants help with what tests to get. They are seeking a symptom work-up and test recommendations (e.g., "I have a cough", "I'm short of breath", "what tests should I do?", "my chest hurts when I exercise").

- patient_education: The user is asking for general information, explanations, or education about a condition, medication, procedure, or health topic. They are NOT primarily describing their own symptoms for a work-up (e.g., "What is asthma?", "How does spirometry work?", "What is COPD?", "Explain pulmonary embolism", "What are the symptoms of heart failure?", "What is a D-dimer test?").

Use the full conversation context. If the user has been in a symptom flow and now asks a factual question about a condition or test, use patient_education. If they are describing how they feel or asking what to do next for their case, use symptom_consultation.

Conversation history (recent):
{history_summary}

User's latest message:
{latest_message}

Respond with valid JSON only, no other text:
{{"intent": "symptom_consultation" | "patient_education"}}
"""


def classify_intent(latest_message: str, conversation_history: list[dict]) -> IntentType:
    """
    Classify user intent from latest message and history.
    Returns "symptom_consultation" or "patient_education".
    """
    llm = LLMAgent()
    parser = JsonOutputParser()
    prompt = ChatPromptTemplate.from_messages([("system", _INTENT_SYSTEM)])

    # Build a short history string for context (last few exchanges)
    history_parts = []
    for msg in conversation_history[-6:]:  # last 3 exchanges
        role = msg.get("role", "")
        content = (msg.get("content") or "").strip()
        if content:
            history_parts.append(f"{role}: {content[:200]}")
    history_str = "\n".join(history_parts) if history_parts else "(no prior messages)"

    response = llm.invoke(
        prompt,
        latest_message=latest_message,
        history_summary=history_str,
    )
    try:
        parsed = parser.parse(response)
        intent = parsed.get("intent", "symptom_consultation")
        if intent not in ("symptom_consultation", "patient_education"):
            intent = "symptom_consultation"
        logger.info("classify_intent: %s -> %s", latest_message[:50], intent)
        return intent
    except Exception as e:
        logger.warning("Intent parse failed, defaulting to symptom_consultation: %s", e)
        return "symptom_consultation"
