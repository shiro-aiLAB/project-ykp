"""Prediction domain models."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class PredictionDetail:
    """A per-player prediction detail."""

    player_id: str
    rank: int
    score: float
    reasoning: str | None = None


@dataclass(frozen=True)
class Prediction:
    """A prediction generated for a race."""

    prediction_id: str
    race_id: str
    model_category: str
    model_version: str
    prediction_type: str
    predicted_order: str
    confidence: float | None = None
    expected_development: str | None = None
    reasoning: str | None = None
    details: tuple[PredictionDetail, ...] = field(default_factory=tuple)

