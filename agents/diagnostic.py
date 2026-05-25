"""Diagnostic agent: produces a diagnostic summary for the doctor."""

from __future__ import annotations

from typing import Optional

from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser

from core.llm import LLMAgent

_llm_agent: Optional[LLMAgent] = None


def _get_llm() -> LLMAgent:
    global _llm_agent
    if _llm_agent is None:
        _llm_agent = LLMAgent()
    return _llm_agent


def diagnostic_agent(conversation: list, lab_report: str, scan_report: str) -> dict:
    """Produce diagnostic report from conversation + lab + scan; returns {diagnostic_report}."""
    prompt = ChatPromptTemplate.from_messages(
        [
            (
                "system",
                """
                You are a Diagnostic Agent. You will receive:
                - The full conversation history between a patient and the assistant (including symptoms and context).
                - The findings from the patient's lab report.
                - The findings from the patient's scan result.

                Your job is to:
                - Analyze the conversation, lab report, and scan result together.
                - Provide a diagnostic summary: what is most likely going on with the patient, what are the key concerns, and what should the doctor focus on.
                - Highlight any urgent or abnormal findings.
                - Suggest next steps for the doctor (e.g., further tests, referrals, or immediate actions).
                - Do NOT provide a final diagnosis or treatment plan, but give a clear, structured report for the doctor to review.

                Respond in JSON format:
                {{
                    "diagnostic_report": string // Your structured summary for the doctor
                }}

                Conversation history:
                {conversation}

                Lab report findings:
                {lab_report}

                Scan result findings:
                {scan_report}
                """,
            )
        ]
    )
    output_parser = JsonOutputParser()
    llm = _get_llm()
    response = llm.invoke(
        prompt,
        conversation=conversation,
        lab_report=lab_report,
        scan_report=scan_report,
    )
    return output_parser.parse(response)
