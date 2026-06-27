"""Reflection domain model."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class Reflection:
    """Reflection generated from an evaluation."""

    reflection_id: str
    race_id: str
    prediction_id: str | None
    evaluation_id: str
    grade_category: str
    failure_reason: str
    detail: str
    improvement_hypothesis: str | None = None
    suggested_rule_change: str | None = None
    created_at: datetime | None = None

