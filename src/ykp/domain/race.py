"""Race domain model."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date

from ykp.domain.line import Line
from ykp.domain.player import Player


@dataclass(frozen=True)
class Race:
    """A keirin race with players and lines."""

    race_id: str
    race_date: date | None
    venue: str
    race_number: int
    grade_category: str
    race_name: str | None = None
    distance_m: int | None = None
    weather: str | None = None
    track_condition: str | None = None
    players: tuple[Player, ...] = field(default_factory=tuple)
    lines: tuple[Line, ...] = field(default_factory=tuple)

