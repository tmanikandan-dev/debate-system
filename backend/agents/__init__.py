"""Agents package: the four debating agents and their shared base class."""

from .base_agent import BaseAgent
from .optimist import OptimistAgent
from .critic import CriticAgent
from .fact_checker import FactCheckerAgent
from .judge import JudgeAgent

__all__ = [
    "BaseAgent",
    "OptimistAgent",
    "CriticAgent",
    "FactCheckerAgent",
    "JudgeAgent",
]
