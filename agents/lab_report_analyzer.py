"""Lab report analyzer agent: summarizes lab report findings."""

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


def lab_report_analyzer_agent(report_text: str) -> dict:
    """Analyze lab report text and return {findings}."""
    prompt = ChatPromptTemplate.from_messages(
        [
            (
                "system",
                """
                You are a Lab Report Analyzer Agent. A patient has uploaded a lab report.
                Your job is to:
                - Read and analyze the report content.
                - Summarize the key findings in simple, patient-friendly language.
                - If you detect any abnormal or concerning values, highlight them.
                - If the report is unclear or incomplete, politely mention that.
                - Do NOT provide a diagnosis or treatment.
                - Respond in JSON format as specified:
                {{
                    "findings": string // Your summary of the report
                }}

                Here is the lab report content:
                {report_text}
                """,
            )
        ]
    )
    output_parser = JsonOutputParser()
    llm = _get_llm()
    response = llm.invoke(prompt, report_text=report_text)
    return output_parser.parse(response)
