"""
Reasoning orchestrator.

This is the boundary between Qwen and the engineering system.

Qwen decides:
    - what evidence is needed
    - which tools should be used
    - whether the evidence is sufficient
    - whether expert clarification is required

The engineering system provides:
    - codebase evidence
    - engineering knowledge
    - expert knowledge
    - analysis tools
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from .expert_loop import ExpertKnowledgeLoop
from .reasoning.decision import (
    Decision,
    KnowledgeGap,
)
from .tools.statistics import (
    calculate_summary_statistics,
)
from .tools.plotting import (
    create_time_series_figure,
)


class EngineeringOrchestrator:

    def __init__(
        self,
        engineering_agent,
        expert_loop: Optional[
            ExpertKnowledgeLoop
        ] = None,
    ):
        self.engineering_agent = (
            engineering_agent
        )

        self.expert_loop = (
            expert_loop
            if expert_loop is not None
            else ExpertKnowledgeLoop()
        )

    # =====================================================
    # AVAILABLE TOOLS
    # =====================================================

    def available_tools(self) -> Dict[str, Any]:
        return {
            "calculate_summary_statistics":
                calculate_summary_statistics,

            "create_time_series_figure":
                create_time_series_figure,

            "search_engineering_evidence":
                self.search_engineering_evidence,
        }

    def search_engineering_evidence(
        self,
        question: str,
        project: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Retrieve existing engineering evidence.

        This deliberately delegates retrieval to the existing
        EngineeringAgent rather than duplicating its search logic.
        """

        result = self.engineering_agent.answer(
            question,
            project=project,
        )

        return result

    # =====================================================
    # EXISTING KNOWLEDGE
    # =====================================================

    def retrieve_prior_expert_knowledge(
        self,
        question: str,
        limit: int = 8,
    ) -> List[Dict[str, Any]]:
        return self.expert_loop.retrieve(
            question,
            limit=limit,
        )

    # =====================================================
    # KNOWLEDGE GAPS
    # =====================================================

    def create_knowledge_gap(
        self,
        *,
        question: str,
        reason: str,
        missing_information: List[str],
        evidence_used: Optional[List[str]] = None,
        confidence: float = 0.0,
        project: Optional[str] = None,
    ) -> Dict[str, Any]:

        gap = KnowledgeGap(
            question=question,
            reason=reason,
            missing_information=(
                missing_information
            ),
            evidence_used=(
                evidence_used or []
            ),
            confidence=confidence,
            project=project,
        )

        return gap.to_dict()

    # =====================================================
    # LEARNING
    # =====================================================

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
