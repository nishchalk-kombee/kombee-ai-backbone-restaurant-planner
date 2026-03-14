from backbone.schemas import ComplexityAssessment, CostDecision, RiskCheck, TaskType


class TaskComplexityEngine:
    def evaluate(self, prompt: str, task_type: TaskType) -> ComplexityAssessment:
        length_score = min(len(prompt.split()) / 40, 1.0)
        bonus = 0.2 if task_type in {TaskType.REASONING, TaskType.CODING} else 0.0
        score = round(min(length_score + bonus, 1.0), 2)

        if score >= 0.75:
            label = "high"
        elif score >= 0.4:
            label = "medium"
        else:
            label = "low"

        return ComplexityAssessment(score=score, label=label)


class CostPolicyEngine:
    def __init__(self, monthly_budget_usd: float) -> None:
        self.monthly_budget_usd = monthly_budget_usd

    def evaluate(self, task_type: TaskType, complexity: ComplexityAssessment) -> CostDecision:
        use_premium_path = task_type != TaskType.LIGHTWEIGHT and complexity.label != "low"
        return CostDecision(
            approved=True,
            policy_name="default-monthly-budget",
            estimated_budget_remaining_usd=self.monthly_budget_usd,
            use_premium_path=use_premium_path,
        )


class RiskComplianceValidator:
    def validate(self, prompt: str) -> RiskCheck:
        lowered = prompt.lower()
        blocked_terms = {"password", "secret key", "credit card"}
        matched = sorted(term for term in blocked_terms if term in lowered)
        return RiskCheck(
            approved=not matched,
            issues=[f"Sensitive term detected: {term}" for term in matched],
        )
