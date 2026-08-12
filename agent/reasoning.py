from __future__ import annotations

import json
from pathlib import Path

from .models import (
    BiomechanicalRequirement,
    Capability,
    Decision,
    DecisionStatus,
    EngineeringPlan,
    Evidence,
    EvidenceType,
    PipelineStep,
)


class EngineeringReasoner:
    """
    Converts scientific intent into biomechanical requirements.

    This layer intentionally does not select project-specific scripts.
    """

    def __init__(self, knowledge_root: str = "knowledge"):
        self.root = Path(knowledge_root)

        with open(
            self.root / "biomechanics" / "concepts.json",
            "r",
            encoding="utf-8",
        ) as f:
            self.concepts = json.load(f)

        with open(
            self.root / "opensim" / "api.json",
            "r",
            encoding="utf-8",
        ) as f:
            self.opensim = json.load(f)

    def analyze_request(self, request: str) -> EngineeringPlan:
        request_lower = request.lower()

        plan = EngineeringPlan(
            user_request=request,
        )

        if self._mentions_knee_moments(request_lower):
            plan.biomechanical_goal = (
                "Estimate knee joint moments during the requested activity."
            )

            requirement = BiomechanicalRequirement(
                name="inverse_dynamics",
                purpose=self.concepts["inverse_dynamics"]["purpose"],
                inputs=self.concepts["inverse_dynamics"]["requires"],
                outputs=self.concepts["inverse_dynamics"]["produces"],
                evidence=[
                    Evidence(
                        source="knowledge/biomechanics/concepts.json",
                        evidence_type=EvidenceType.BIOMECHANICS,
                        statement=(
                            "Joint moments are treated as an inverse-dynamics "
                            "analysis objective."
                        ),
                    )
                ],
            )

            plan.requirements.append(requirement)

            ik = Capability(
                name="inverse_kinematics",
                description=self.opensim["InverseKinematicsTool"]["purpose"],
                provider="OpenSim",
                inputs=self.opensim["InverseKinematicsTool"]["inputs"],
                outputs=self.opensim["InverseKinematicsTool"]["outputs"],
                evidence=[
                    Evidence(
                        source="OpenSim API",
                        evidence_type=EvidenceType.OPENSIM_API,
                        statement=(
                            "InverseKinematicsTool is the OpenSim API "
                            "tool for inverse kinematics."
                        ),
                    )
                ],
            )

            id_tool = Capability(
                name="inverse_dynamics",
                description=self.opensim["InverseDynamicsTool"]["purpose"],
                provider="OpenSim",
                inputs=self.opensim["InverseDynamicsTool"]["inputs"],
                outputs=self.opensim["InverseDynamicsTool"]["outputs"],
                evidence=[
                    Evidence(
                        source="OpenSim API",
                        evidence_type=EvidenceType.OPENSIM_API,
                        statement=(
                            "InverseDynamicsTool performs inverse dynamics "
                            "using the model and coordinate trajectories."
                        ),
                    )
                ],
            )

            plan.steps.extend(
                [
                    PipelineStep(
                        name="kinematics",
                        purpose="Obtain model coordinate trajectories.",
                        capabilities=[ik],
                        inputs=["marker trajectories", "model"],
                        outputs=["coordinate trajectories"],
                    ),
                    PipelineStep(
                        name="inverse_dynamics",
                        purpose="Estimate generalized forces associated with the observed motion.",
                        capabilities=[id_tool],
                        inputs=[
                            "model",
                            "coordinate trajectories",
                            "external loads",
                        ],
                        outputs=["generalized forces"],
                    ),
                ]
            )

            plan.decisions.extend(
                [
                    Decision(
                        name="model",
                        question="Which OpenSim model should be used?",
                        why_it_matters=(
                            "The model determines the coordinates, bodies, "
                            "joints, inertial properties, and resulting "
                            "joint quantities."
                        ),
                    ),
                    Decision(
                        name="moment_definition",
                        question=(
                            "Which knee moment quantity should be extracted?"
                        ),
                        why_it_matters=(
                            "The desired coordinate and sign convention "
                            "determine which output should be analyzed."
                        ),
                    ),
                    Decision(
                        name="normalization",
                        question=(
                            "Should the moment be normalized, and if so how?"
                        ),
                        why_it_matters=(
                            "Normalization changes the quantity used for "
                            "between-subject or between-condition comparison."
                        ),
                    ),
                ]
            )

        return plan

    @staticmethod
    def _mentions_knee_moments(request: str) -> bool:
        return (
            "knee moment" in request
            or "knee moments" in request
            or (
                "knee" in request
                and "moment" in request
            )
        )
