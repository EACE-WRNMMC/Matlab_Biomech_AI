"""
Qwen reasoning interface.

Qwen is the decision-maker. It does not directly access the
filesystem or execute analysis. It requests capabilities from
the engineering orchestrator, which executes deterministic tools
and returns structured evidence.
"""

from __future__ import annotations

import json
import re
from typing import Any, Dict, List, Optional
from urllib.request import Request, urlopen


class QwenReasoner:
    def __init__(
        self,
        model: str = "qwen-matlab",
        base_url: str = "http://localhost:11434",
        timeout: int = 300,
    ):
        self.model = model
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    # =========================================================
    # OLLAMA
    # =========================================================

    def chat(
        self,
        messages: List[Dict[str, str]],
    ) -> str:
        payload = {
            "model": self.model,
            "messages": messages,
            "stream": False,
            "format": "json",
            "options": {
                "temperature": 0.1,
            },
        }

        request = Request(
            f"{self.base_url}/api/chat",
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
            },
            method="POST",
        )

        with urlopen(
            request,
            timeout=self.timeout,
        ) as response:
            result = json.loads(
                response.read().decode("utf-8")
            )

        return (
            result
            .get("message", {})
            .get("content", "")
        )

    # =========================================================
    # REASONING
    # =========================================================

    def decide(
        self,
        *,
        question: str,
        evidence: Optional[Dict[str, Any]] = None,
        previous_decision: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:

        prompt = self._decision_prompt(
            question=question,
            evidence=evidence or {},
            previous_decision=previous_decision,
        )

        response = self.chat(
            [
                {
                    "role": "system",
                    "content": (
                        "You are the reasoning engine for a "
                        "scientific and engineering assistant. "
                        "Reason from evidence. Do not invent "
                        "project conventions. If information "
                        "required for an informed engineering "
                        "decision is missing, explicitly identify "
                        "it. You can request tools and additional "
                        "evidence. Return JSON only."
                    ),
                },
                {
                    "role": "user",
                    "content": prompt,
                },
            ]
        )

        return self._parse_json(response)

    def _decision_prompt(
        self,
        *,
        question: str,
        evidence: Dict[str, Any],
        previous_decision: Optional[Dict[str, Any]],
    ) -> str:

        return f"""
Engineering question:

{question}

Project:

{json.dumps(
    evidence.get("project"),
    indent=2,
    default=str,
)}

Evidence currently available:

{json.dumps(
    evidence,
    indent=2,
    default=str,
)}

Previous reasoning decision:

{json.dumps(
    previous_decision,
    indent=2,
    default=str,
)}

Determine the next best action.

Available actions:

- request_evidence
  Obtain additional engineering/codebase evidence.

- calculate_statistics
  Calculate descriptive numerical statistics from supplied data.

- create_figure
  Create a visualization from supplied data.

- ask_expert
  The available information is insufficient for a reliable
  engineering decision and a human expert must provide missing
  domain knowledge.

- answer
  Enough evidence exists to answer the question.

- reject
  The request cannot reasonably be completed.

Return exactly:

{{
  "status": "needs_action | needs_information | answered | rejected",
  "confidence": 0.0,
  "reasoning": "brief explanation",
  "actions": [
    {{
      "tool": "request_evidence | calculate_statistics | create_figure | ask_expert",
      "purpose": "what this action establishes",
      "arguments": {{}}
    }}
  ],
  "missing_information": [],
  "answer": null
}}

Rules:

1. Do not claim that evidence exists unless it is actually present.
2. Do not treat an implementation example as a universal rule.
3. Distinguish project-specific conventions from general engineering
   knowledge.
4. If a decision depends on an undocumented convention, identify the
   convention as missing information.
5. Use numerical tools when actual numerical analysis is needed.
6. Use plotting when a figure would materially help answer the question.
7. Do not request tools merely because they exist.
8. If evidence is sufficient, answer directly.
9. If expert clarification is required, state precisely what the expert
   needs to provide.
10. Do not manufacture confidence from weak lexical matches.
"""

    # =========================================================
    # JSON PARSING
    # =========================================================

    @staticmethod
    def _parse_json(
        response: str,
    ) -> Dict[str, Any]:

        response = response.strip()

        try:
            value = json.loads(response)

            if isinstance(value, dict):
                return value

        except json.JSONDecodeError:
            pass

        # Models occasionally add markdown fences despite
        # being instructed not to.
        match = re.search(
            r"```(?:json)?\s*(\{.*?\})\s*```",
            response,
            flags=re.DOTALL,
        )

        if match:
            try:
                value = json.loads(
                    match.group(1)
                )

                if isinstance(value, dict):
                    return value

            except json.JSONDecodeError:
                pass

        # Final recovery attempt.
        start = response.find("{")
        end = response.rfind("}")

        if start >= 0 and end > start:
            try:
                value = json.loads(
                    response[start:end + 1]
                )

                if isinstance(value, dict):
                    return value

            except json.JSONDecodeError:
                pass

        raise ValueError(
            "Qwen returned invalid structured reasoning:\n"
            + response
        )
