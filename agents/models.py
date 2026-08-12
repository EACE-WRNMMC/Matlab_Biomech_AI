from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Optional


class EvidenceType(str, Enum):
    BIOMECHANICS = "biomechanics"
    OPENSIM_API = "opensim_api"
    TOOL_CAPABILITY = "tool_capability"
    EXAMPLE = "example"
    USER_CONFIRMATION = "user_confirmation"
    INFERENCE = "inference"


class DecisionStatus(str, Enum):
    RESOLVED = "resolved"
    UNCERTAIN = "uncertain"
    BLOCKED = "blocked"


@dataclass
class Evidence:
    source: str
    evidence_type: EvidenceType
    statement: str
    confidence: float = 1.0
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class BiomechanicalRequirement:
    name: str
    purpose: str
    inputs: list[str] = field(default_factory=list)
    outputs: list[str] = field(default_factory=list)
    assumptions: list[str] = field(default_factory=list)
    evidence: list[Evidence] = field(default_factory=list)


@dataclass
class Capability:
    name: str
    description: str
    provider: str
    inputs: list[str] = field(default_factory=list)
    outputs: list[str] = field(default_factory=list)
    evidence: list[Evidence] = field(default_factory=list)


@dataclass
class Decision:
    name: str
    question: str
    proposed_value: Optional[str] = None
    confidence: float = 0.0
    status: DecisionStatus = DecisionStatus.UNCERTAIN
    evidence: list[Evidence] = field(default_factory=list)
    why_it_matters: str = ""


@dataclass
class PipelineStep:
    name: str
    purpose: str
    capabilities: list[Capability] = field(default_factory=list)
    inputs: list[str] = field(default_factory=list)
    outputs: list[str] = field(default_factory=list)
    evidence: list[Evidence] = field(default_factory=list)


@dataclass
class EngineeringPlan:
    user_request: str
    biomechanical_goal: Optional[str] = None
    requirements: list[BiomechanicalRequirement] = field(default_factory=list)
    steps: list[PipelineStep] = field(default_factory=list)
    decisions: list[Decision] = field(default_factory=list)
    evidence: list[Evidence] = field(default_factory=list)

    @property
    def blocked(self) -> bool:
        return any(
            d.status == DecisionStatus.BLOCKED
            for d in self.decisions
        )

    @property
    def unresolved_decisions(self) -> list[Decision]:
        return [
            d for d in self.decisions
            if d.status != DecisionStatus.RESOLVED
        ]
