"""Line domain model."""

from __future__ import annotations

from dataclasses import dataclass, field

from ykp.domain.player import Player


@dataclass(frozen=True)
class Line:
    """A line formation in a race."""

    line_id: str
    race_id: str
    players: tuple[Player, ...] = field(default_factory=tuple)
    leader: Player | None = None
    second: Player | None = None
    third: Player | None = None
    is_solo: bool = False
    has_seri: bool = False
    line_size: int | None = None

