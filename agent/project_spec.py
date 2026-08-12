from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Dict, List


@dataclass
class ProjectStage:
    name: str
    purpose: str = ""
    inputs: List[str] = field(default_factory=list)
    outputs: List[str] = field(default_factory=list)
    dependencies: List[str] = field(default_factory=list)


@dataclass
class AnalysisPlan:
    subject_level: List[str] = field(
        default_factory=list
    )

    group_level: List[str] = field(
        default_factory=list
    )

    statistics: List[str] = field(
        default_factory=list
    )

    figures: List[str] = field(
        default_factory=list
    )


@dataclass
class ProjectSpecification:
    """
    General specification for a new biomechanics project.

    This deliberately contains no OI/SFxO/SpineHealth assumptions.
    """

    name: str

    description: str = ""

    inputs: List[str] = field(
        default_factory=list
    )

    stages: List[ProjectStage] = field(
        default_factory=list
    )

    analysis: AnalysisPlan = field(
        default_factory=AnalysisPlan
    )

    outputs: List[str] = field(
        default_factory=list
    )

    conventions: Dict[str, Any] = field(
        default_factory=dict
    )

    unresolved_questions: List[str] = field(
        default_factory=list
    )

    def to_dict(self) -> Dict[str, Any]:

        return asdict(self)

    def add_stage(
        self,
        name: str,
        purpose: str = "",
        inputs: List[str] | None = None,
        outputs: List[str] | None = None,
        dependencies: List[str] | None = None,
    ) -> None:

        self.stages.append(
            ProjectStage(
                name=name,
                purpose=purpose,
                inputs=inputs or [],
                outputs=outputs or [],
                dependencies=dependencies or [],
            )
        )

    def validate(self) -> List[str]:

        errors = []

        if not self.name:
            errors.append(
                "Project name is required."
            )

        if not self.stages:
            errors.append(
                "At least one processing stage is required."
            )

        stage_names = {
            stage.name
            for stage in self.stages
        }

        for stage in self.stages:

            for dependency in stage.dependencies:

                if dependency not in stage_names:

                    errors.append(
                        f"Stage '{stage.name}' depends on "
                        f"unknown stage '{dependency}'."
                    )

        return errors
