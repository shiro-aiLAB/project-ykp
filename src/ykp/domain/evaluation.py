"""Evaluation domain model."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class Evaluation:
    """Evaluation of prediction or simulation results against actual results."""

    evaluation_id: str
    race_id: str
    prediction_id: str | None = None
    simulation_id: str | None = None
    is_hit: bool | None = None
    hit_type: str | None = None
    order_match_level: str | None = None
    development_match: str | None = None
    initiative_match: str | None = None
    line_match: str | None = None
    score_gap_note: str | None = None
    evaluated_at: datetime | None = None

