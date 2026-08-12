"""
Structured reasoning decisions.

A decision is deliberately independent of any particular LLM.
Qwen can produce this structure, but the rest of the system can
consume it without knowing which model produced it.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


@dataclass
class KnowledgeGap:
    question: str
    reason: str
    evidence_used: List[str] = field(default_factory=list)
    missing_information: List[str] = field(default_factory=list)
    confidence: float = 0.0
    project: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        return {
            "status": "needs_information",
            "question": self.question,
            "reason": self.reason,
            "evidence_used": self.evidence_used,
            "missing_information": self.missing_information,
            "confidence": round(
                self.confidence,
                3,
            ),
            "project": self.project,
        }


@dataclass
class Decision:
    status: str
    confidence: float
    answer: Optional[str] = None
    knowledge_gap: Optional[KnowledgeGap] = None
    evidence: Dict[str, Any] = field(default_factory=dict)
    actions: List[Dict[str, Any]] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        result = {
            "status": self.status,
            "confidence": round(
                self.confidence,
                3,
            ),
            "answer": self.answer,
            "evidence": self.evidence,
            "actions": self.actions,
        }

        if self.knowledge_gap:
            result["knowledge_gap"] = (
                self.knowledge_gap.to_dict()
            )

        return result
