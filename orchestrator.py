"""
Engineering reasoning orchestrator.

Qwen determines what information or tools are required.
Python executes those tools deterministically.
The resulting evidence is returned to Qwen for the next decision.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from .expert_loop import ExpertKnowledgeLoop
from .reasoning.decision import KnowledgeGap
from .reasoning.qwen import QwenReasoner
from .tools.statistics import calculate_summary_statistics
from .tools.plotting import create_time_series_figure


class EngineeringOrchestrator:

    def __init__(
        self,
        engineering_agent,
        expert_loop: Optional[ExpertKnowledgeLoop] = None,
        reasoner: Optional[QwenReasoner] = None,
        max_steps: int = 6,
    ):
        self.engineering_agent = engineering_agent

        self.expert_loop = (
            expert_loop
            if expert_loop is not None
            else ExpertKnowledgeLoop()
        )

        self.reasoner = (
            reasoner
            if reasoner is not None
            else QwenReasoner()
        )

        self.max_steps = max_steps

    # =========================================================
    # PUBLIC API
    # =========================================================

    def answer(
        self,
        question: str,
        project: Optional[str] = None,
        data: Any = None,
    ) -> Dict[str, Any]:

        evidence: Dict[str, Any] = {
            "question": question,
            "project": project,
            "prior_expert_knowledge": (
                self.retrieve_prior_expert_knowledge(
                    question
                )
            ),
        }

        if data is not None:
            evidence["input_data"] = data

        previous_decision = None
        trace = []

        for step in range(self.max_steps):

            decision = self.reasoner.decide(
                question=question,
                evidence=evidence,
                previous_decision=previous_decision,
            )

            trace.append(
                {
                    "step": step + 1,
                    "decision": decision,
                }
            )

            status = decision.get("status")

            if status == "answered":
                return {
                    "status": "answered",
                    "confidence": decision.get(
                        "confidence",
                        0.0,
                    ),
                    "answer": decision.get(
                        "answer"
                    ),
                    "reasoning": decision.get(
                        "reasoning"
                    ),
                    "evidence": evidence,
                    "trace": trace,
                }

            if status == "rejected":
                return {
                    "status": "rejected",
                    "confidence": decision.get(
                        "confidence",
                        0.0,
                    ),
                    "reasoning": decision.get(
                        "reasoning"
                    ),
                    "evidence": evidence,
                    "trace": trace,
                }

            if status == "needs_information":
                return self._build_knowledge_gap(
                    question=question,
                    project=project,
                    decision=decision,
                    evidence=evidence,
                    trace=trace,
                )

            actions = decision.get(
                "actions",
                [],
            )

            if not actions:
                return {
                    "status": "needs_information",
                    "confidence": decision.get(
                        "confidence",
                        0.0,
                    ),
                    "reasoning": (
                        "Qwen could not identify a "
                        "reliable next action."
                    ),
                    "missing_information": (
                        decision.get(
                            "missing_information",
                            [],
                        )
                    ),
                    "evidence": evidence,
                    "trace": trace,
                }

            for action in actions:
                result = self.execute_action(
                    action=action,
                    question=question,
                    project=project,
                    data=data,
                )

                evidence.setdefault(
                    "tool_results",
                    [],
                ).append(
                    {
                        "action": action,
                        "result": result,
                    }
                )

            previous_decision = decision

        return {
            "status": "needs_information",
            "confidence": 0.0,
            "reasoning": (
                "The reasoning loop reached its "
                "maximum number of steps."
            ),
            "evidence": evidence,
            "trace": trace,
        }

    # =========================================================
    # TOOL EXECUTION
    # =========================================================

    def execute_action(
        self,
        *,
        action: Dict[str, Any],
        question: str,
        project: Optional[str],
        data: Any,
    ) -> Dict[str, Any]:

        tool = action.get("tool")
        arguments = action.get(
            "arguments",
            {},
        )

        if tool == "request_evidence":
            return self.search_engineering_evidence(
                question=arguments.get(
                    "question",
                    question,
                ),
                project=project,
            )

        if tool == "calculate_statistics":
            analysis_data = arguments.get(
                "data",
                data,
            )

            if analysis_data is None:
                return {
                    "error": (
                        "No numerical data was supplied."
                    )
                }

            return calculate_summary_statistics(
                data=analysis_data,
                variables=arguments.get(
                    "variables"
                ),
            )

        if tool == "create_figure":
            figure_data = arguments.get(
                "data",
                data,
            )

            if figure_data is None:
                return {
                    "error": (
                        "No plotting data was supplied."
                    )
                }

            return create_time_series_figure(
                data=figure_data,
                x=arguments["x"],
                y=arguments["y"],
                output_path=arguments[
                    "output_path"
                ],
                title=arguments.get("title"),
                x_label=arguments.get(
                    "x_label"
                ),
                y_label=arguments.get(
                    "y_label"
                ),
            )

        if tool == "ask_expert":
            return {
                "status": "expert_required",
                "question": question,
                "missing_information": (
                    action.get(
                        "arguments",
                        {},
                    ).get(
                        "missing_information",
                        [],
                    )
                ),
            }

        return {
            "error": (
                f"Unknown reasoning tool: {tool}"
            )
        }

    # =========================================================
    # ENGINEERING EVIDENCE
    # =========================================================

    def search_engineering_evidence(
        self,
        question: str,
        project: Optional[str] = None,
    ) -> Dict[str, Any]:

        return self.engineering_agent.answer(
            question,
            project=project,
        )

    # =========================================================
    # EXPERT KNOWLEDGE
    # =========================================================

    def retrieve_prior_expert_knowledge(
        self,
        question: str,
        limit: int = 8,
    ) -> List[Dict[str, Any]]:

        return self.expert_loop.retrieve(
            question,
            limit=limit,
        )

    def learn_from_expert(
        self,
        *,
        question: str,
        concept: str,
        principle: str,
        decision: str,
        rationale: str = "",
        implementation_notes=None,
        common_errors=None,
        keywords=None,
        expert_answer: str = "",
    ) -> Dict[str, Any]:

        return self.expert_loop.learn(
            question=question,
            concept=concept,
            principle=principle,
            decision=decision,
            rationale=rationale,
            implementation_notes=(
                implementation_notes
            ),
            common_errors=common_errors,
            keywords=keywords,
            expert_answer=expert_answer,
        )

    # =========================================================
    # KNOWLEDGE GAP
    # =========================================================

    def _build_knowledge_gap(
        self,
        *,
        question: str,
        project: Optional[str],
        decision: Dict[str, Any],
        evidence: Dict[str, Any],
        trace: List[Dict[str, Any]],
    ) -> Dict[str, Any]:

        gap = KnowledgeGap(
            question=question,
            reason=decision.get(
                "reasoning",
                "Additional engineering information "
                "is required.",
            ),
            missing_information=decision.get(
                "missing_information",
                [],
            ),
            evidence_used=[
                "Qwen reasoning trace",
                "prior expert knowledge",
                "engineering evidence",
            ],
            confidence=float(
                decision.get(
                    "confidence",
                    0.0,
                )
            ),
            project=project,
        )

        return {
            "status": "needs_information",
            "confidence": decision.get(
                "confidence",
                0.0,
            ),
            "knowledge_gap": gap.to_dict(),
            "evidence": evidence,
            "trace": trace,
        }
