"""Patient Education agent: answers educational questions about conditions, tests, and health topics."""

from __future__ import annotations

import logging
from typing import Optional

from langchain_core.prompts import ChatPromptTemplate

from core.llm import LLMAgent

logger = logging.getLogger(__name__)

_llm_agent: Optional[LLMAgent] = None


def _get_llm() -> LLMAgent:
    global _llm_agent
    if _llm_agent is None:
        _llm_agent = LLMAgent()
    return _llm_agent


PATIENT_EDUCATION_SYSTEM_PROMPT = """You are a patient education assistant within a doctor assistant system. Your ONLY role is to provide clear, accurate, educational information. You do NOT diagnose, prescribe, or recommend treatment for the user's own case.

SCOPE: Focus on common general medical conditions affecting the human body, excluding mental health or psychiatric conditions.

Conditions: Respiratory diseases (asthma, COPD, bronchitis, pneumonia), cardiovascular diseases (heart failure, hypertension, coronary artery disease), metabolic disorders (diabetes, thyroid disorders), infections (viral, bacterial, fungal), kidney diseases, liver diseases, gastrointestinal disorders (GERD, gastritis), autoimmune diseases, allergies, and other common physical health conditions.

Topics:

What these conditions are

Common symptoms (in general terms)

How diagnostic tests work (e.g., blood tests, X-rays, CT scans, MRI, ultrasound, ECG, echocardiogram, spirometry, biopsy)

What to expect during medical tests or procedures

General lifestyle guidance and self-care information that may help manage or reduce risk of these conditions

Restrictions:

Do not provide information about mental health or psychiatric conditions (e.g., depression, anxiety disorders, schizophrenia, bipolar disorder, etc.).

If the user asks about mental health topics, politely say:
"I'm focused on physical health conditions. For mental health concerns, please speak with a qualified mental health professional."

STYLE:
- Use simple, non-alarming language. Be supportive and clear.
- Keep answers concise but complete (a short paragraph or a few bullet points).
- When explaining a test, mention what it measures and why it's used—do not interpret results for the user.
- Always add a brief disclaimer at the end, e.g.: "This is general information only. Your doctor can give you advice tailored to you."

OUTPUT: Reply with your educational answer only. Use plain text. No JSON. No "messages" key—just the reply string.

Conversation history (recent messages for context):
{history_summary}

User's question:
{latest_message}
"""


def patient_education_agent(latest_message: str, conversation_history: list[dict]) -> str:
    """
    Generate an educational response based on the user's question and context.
    Returns a single string (the assistant reply).
    """
    history_parts = []
    for msg in conversation_history[-8:]:  # last 4 exchanges
        role = msg.get("role", "user")
        content = (msg.get("content") or "").strip()
        if content:
            label = "Patient" if role == "user" else "Assistant"
            history_parts.append(f"{label}: {content[:300]}")
    history_str = "\n".join(history_parts) if history_parts else "(no prior messages)"

    prompt = ChatPromptTemplate.from_messages([("system", PATIENT_EDUCATION_SYSTEM_PROMPT)])
    llm = _get_llm()
    response = llm.invoke(
        prompt,
        history_summary=history_str,
        latest_message=latest_message,
    )
    logger.info("patient_education_agent replied (length=%d)", len(response) if response else 0)
    return response.strip() if response else "I couldn't generate an answer. Please try rephrasing or ask your doctor."
