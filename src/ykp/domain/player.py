"""Player-related domain models."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class Ability:
    """Stable ability and racing style tendencies for a player."""

    leg_type: str | None = None
    win_rate: float | None = None
    place_rate: float | None = None
    b_count: int | None = None
    h_count: int | None = None
    s_count: int | None = None
    senko_score: float | None = None
    makuri_score: float | None = None
    sashi_score: float | None = None
    oikomi_score: float | None = None


@dataclass(frozen=True)
class Condition:
    """Recent and temporary condition information for a player."""

    recent_score: float | None = None
    recent_finishes: tuple[str, ...] = field(default_factory=tuple)
    condition_note: str | None = None
    return_from_absence: bool | None = None
    injury_note: str | None = None


@dataclass(frozen=True)
class Player:
    """A player entered in a race."""

    player_id: str
    name: str
    prefecture: str
    bike_number: int
    frame_number: int | None = None
    age: int | None = None
    class_name: str | None = None
    leg_type: str | None = None
    line_group: str | None = None
    line_position: str | None = None
    ability: Ability = field(default_factory=Ability)
    condition: Condition = field(default_factory=Condition)

