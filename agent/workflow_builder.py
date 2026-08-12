from __future__ import annotations

from typing import List

from .project_spec import ProjectSpecification


class WorkflowBuilder:

    STANDARD_STAGES = {
        "motion_capture":
            (
                "Import and standardize motion-capture data."
            ),

        "marker_processing":
            (
                "Process, filter, label, and quality-check "
                "marker trajectories."
            ),

        "scaling":
            (
                "Scale the OpenSim model to the subject."
            ),

        "inverse_kinematics":
            (
                "Calculate subject-specific joint kinematics."
            ),

        "external_loads":
            (
                "Process external forces and moments and "
                "prepare OpenSim external-load inputs."
            ),

        "inverse_dynamics":
            (
                "Calculate net joint moments using subject "
                "kinematics and external loads."
            ),

        "muscle_analysis":
            (
                "Perform muscle-driven analysis such as "
                "static optimization."
            ),

        "emg_processing":
            (
                "Process and normalize EMG signals."
            ),

        "subject_analysis":
            (
                "Extract subject-level metrics and normalize "
                "data into analysis-ready representations."
            ),

        "group_analysis":
            (
                "Aggregate subject-level results."
            ),

        "statistics":
            (
                "Perform predefined statistical analyses."
            ),

        "visualization":
            (
                "Generate analysis figures and publication-ready "
                "visualizations."
            ),
    }

    def build_standard_workflow(
        self,
        project: ProjectSpecification,
        stages: List[str],
    ) -> ProjectSpecification:

        previous = None

        for stage_name in stages:

            purpose = self.STANDARD_STAGES.get(
                stage_name,
                "",
            )

            dependencies = []

            if previous:
                dependencies.append(
                    previous
                )

            project.add_stage(
                name=stage_name,
                purpose=purpose,
                dependencies=dependencies,
            )

            previous = stage_name

        return project

    def build_gait_workflow(
        self,
        project: ProjectSpecification,
        include_emg: bool = False,
        include_muscle_analysis: bool = False,
        include_statistics: bool = True,
    ) -> ProjectSpecification:

        stages = [
            "motion_capture",
            "marker_processing",
            "scaling",
            "inverse_kinematics",
            "external_loads",
            "inverse_dynamics",
        ]

        if include_emg:
            stages.append(
                "emg_processing"
            )

        if include_muscle_analysis:
            stages.append(
                "muscle_analysis"
            )

        stages.append(
            "subject_analysis"
        )

        if include_statistics:
            stages.extend(
                [
                    "group_analysis",
                    "statistics",
                    "visualization",
                ]
            )

        return self.build_standard_workflow(
            project,
            stages,
        )
