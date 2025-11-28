from abc import ABC, abstractmethod
from typing import Any, Dict, List


class RuleResult:
    def __init__(self, triggered: bool, message: str | None = None) -> None:
        self.triggered = triggered
        self.message = message

    def __bool__(self) -> bool:
        return self.triggered


class BaseRule(ABC):
    @abstractmethod
    def evaluate(self, logs: List[Dict[str, Any]]) -> RuleResult:
        ...
