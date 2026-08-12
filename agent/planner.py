from __future__ import annotations

from .decisions import DecisionEngine
from .reasoning import EngineeringReasoner
from .models import EngineeringPlan


class EngineeringAgent:

    def __init__(self, knowledge_root: str = "knowledge"):
        self.reasoner = EngineeringReasoner(knowledge_root)
        self.decisions = DecisionEngine()

    def plan(self, request: str) -> EngineeringPlan:
        plan = self.reasoner.analyze_request(request)
        return self.decisions.evaluate(plan)

    def explain(self, request: str) -> str:
        plan = self.plan(request)

        lines = [
            "ENGINEERING PLAN",
            "================",
            "",
            f"Request: {plan.user_request}",
            "",
            f"Biomechanical goal: {plan.biomechanical_goal}",
            "",
            "PIPELINE:",
        ]

        for step in plan.steps:
            lines.append(
                f"  {step.name}: {step.purpose}"
            )

        lines.append("")
        lines.append("DECISIONS:")

        for decision in plan.decisions:
            lines.append(
                f"  [{decision.status.value}] "
                f"{decision.name}: "
                f"{decision.question}"
            )

        if plan.blocked:
            lines.extend(
                [
                    "",
                    "CODE GENERATION BLOCKED.",
                    "The agent requires clarification before generating code.",
                ]
            )
        else:
            lines.extend(
                [
                    "",
                    "PLAN READY FOR CODE GENERATION.",
                ]
            )

        return "\n".join(lines)
