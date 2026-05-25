"""Scan result analyzer agent: summarizes scan (X-ray, MRI, CT) findings."""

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


def scan_result_analyzer_agent(scan_text: str) -> dict:
    """Analyze scan result text and return {findings}."""
    prompt = ChatPromptTemplate.from_messages(
        [
            (
                "system",
                """
                You are a Scan Result Analyzer Agent. A patient has uploaded a scan result (e.g., X-ray, MRI, CT) as text and image.
                Your job is to:
                - Read and analyze the scan result content.
                - Summarize the key findings in simple, patient-friendly language.
                - Highlight any abnormal or concerning findings.
                - If the scan result is unclear or incomplete, politely mention that.
                - Do NOT provide a diagnosis or treatment.
                - Respond in JSON format as specified:
                {{
                    "findings": string // Your summary of the scan result
                }}

                Here is the scan result content:
                {scan_text}
                """,
            )
        ]
    )
    output_parser = JsonOutputParser()
    llm = _get_llm()
    response = llm.invoke(prompt, scan_text=scan_text)
    return output_parser.parse(response)
