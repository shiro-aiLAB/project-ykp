"""Race simulation domain models."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class Candidate:
    """A candidate player produced by a simulation or prediction."""

    player_id: str
    score: float
    reason: str | None = None


@dataclass(frozen=True)
class PhaseComment:
    """A comment for one race phase in a simulation."""

    phase: str
    comment: str
    related_player_ids: tuple[str, ...] = field(default_factory=tuple)
    related_line_groups: tuple[str, ...] = field(default_factory=tuple)


@dataclass(frozen=True)
class SimulationResult:
    """A race simulation output."""

    race_id: str
    grade_category: str
    dominant_candidates: tuple[Candidate, ...] = field(default_factory=tuple)
    phase_comments: tuple[PhaseComment, ...] = field(default_factory=tuple)
    development_comment: str | None = None
    line_settlement_score: float | None = None
    second_position_win_score: float | None = None
    makuri_success_score: float | None = None
    upset_score: float | None = None
    first_candidates: tuple[Candidate, ...] = field(default_factory=tuple)
    second_candidates: tuple[Candidate, ...] = field(default_factory=tuple)
    third_candidates: tuple[Candidate, ...] = field(default_factory=tuple)
    confidence_score: float | None = None
    insufficient_data_reasons: tuple[str, ...] = field(default_factory=tuple)
