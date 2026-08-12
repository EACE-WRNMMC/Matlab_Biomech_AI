from __future__ import annotations

from .models import Decision, DecisionStatus, EngineeringPlan


DIRECT_ANSWER_THRESHOLD = 0.85
CAVEAT_THRESHOLD = 0.50


class DecisionEngine:

    def evaluate(self, plan: EngineeringPlan) -> EngineeringPlan:
        for decision in plan.decisions:

            if decision.proposed_value is None:
                decision.status = DecisionStatus.BLOCKED
                decision.confidence = 0.0
                continue

            if decision.confidence >= DIRECT_ANSWER_THRESHOLD:
                decision.status = DecisionStatus.RESOLVED

            elif decision.confidence >= CAVEAT_THRESHOLD:
                decision.status = DecisionStatus.UNCERTAIN

            else:
                decision.status = DecisionStatus.BLOCKED

        return plan

    def clarification_questions(
        self,
        plan: EngineeringPlan,
    ) -> list[str]:

        return [
            decision.question
            for decision in plan.decisions
            if decision.status == DecisionStatus.BLOCKED
        ]

    def can_generate_code(self, plan: EngineeringPlan) -> bool:
        return not any(
            d.status == DecisionStatus.BLOCKED
            for d in plan.decisions
        )
