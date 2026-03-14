from backbone.schemas import TaskClassification, TaskType


class UseCaseClassifier:
    """Lightweight task classifier used by the API gateway."""

    def classify(self, prompt: str) -> TaskClassification:
        lowered = prompt.lower()

        coding_keywords = {
            "python",
            "bug",
            "code",
            "debug",
            "function",
            "algorithm",
            "compile",
            "stack trace",
        }
        reasoning_keywords = {
            "strategy",
            "plan",
            "analyze",
            "reason",
            "compare",
            "design",
            "architecture",
            "tradeoff",
        }

        if any(keyword in lowered for keyword in coding_keywords):
            task_type = TaskType.CODING
            confidence = 0.88
        elif any(keyword in lowered for keyword in reasoning_keywords):
            task_type = TaskType.REASONING
            confidence = 0.82
        else:
            task_type = TaskType.LIGHTWEIGHT
            confidence = 0.73

        return TaskClassification(
            task_type=task_type,
            confidence=confidence,
            rationale=f"Prompt matched {task_type.value} heuristics.",
        )
