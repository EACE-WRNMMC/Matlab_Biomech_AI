from __future__ import annotations

from typing import Any, Dict, List, Optional

from .expert_knowledge import ExpertKnowledgeStore


class ExpertKnowledgeLoop:
    """
    Converts knowledge gaps into expert questions and stores
    expert answers as generalizable engineering knowledge.
    """

    def __init__(
        self,
        store: Optional[ExpertKnowledgeStore] = None,
    ):
        self.store = (
            store
            if store is not None
            else ExpertKnowledgeStore()
        )

    # ============================================================
    # SEARCH
    # ============================================================

    def retrieve(
        self,
        question: str,
        limit: int = 8,
    ) -> List[Dict[str, Any]]:

        return self.store.search(
            question,
            limit=limit,
        )

    # ============================================================
    # SAVE EXPERT KNOWLEDGE
    # ============================================================

    def learn(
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

        return self.store.add_record(
            concept=concept,
            principle=principle,
            decision=decision,
            rationale=rationale,
            implementation_notes=implementation_notes,
            common_errors=common_errors,
            keywords=keywords,
            question=question,
            expert_answer=expert_answer,
        )
