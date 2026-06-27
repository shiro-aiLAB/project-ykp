"""Convert validated tabular data into YKP domain models."""

from __future__ import annotations

from datetime import date
from typing import Any

import pandas as pd

from ykp.domain import Ability, Condition, Line, Player, Race


class DomainConversionError(ValueError):
    """Raised when tabular data cannot be converted to domain models."""


class DomainConverter:
    """Convert pandas DataFrames into domain objects."""

    def convert_races(self, races: pd.DataFrame, entries: pd.DataFrame) -> tuple[Race, ...]:
        """Create Race objects from races and entries data frames."""
        self._ensure_required_columns(
            races,
            "races",
            ("race_id", "race_date", "venue", "race_number", "grade_category"),
        )
        self._ensure_required_columns(
            entries,
            "entries",
            ("race_id", "player_id", "bike_number", "player_name", "prefecture"),
        )

        known_race_ids = self._race_ids(races)
        self._ensure_entries_reference_known_races(entries, known_race_ids)

        converted: list[Race] = []
        for row_index, race_row in races.iterrows():
            race_id = self._required_text(race_row, "race_id", "races", row_index)
            race_entries = entries[entries["race_id"].astype(str) == race_id]
            players = tuple(
                self._build_player(entry_row, entry_index)
                for entry_index, entry_row in race_entries.iterrows()
            )
            lines = self._build_lines(race_id, race_row, players)
            converted.append(self._build_race(race_row, row_index, players, lines))

        return tuple(converted)

    def _build_race(
        self,
        row: pd.Series,
        row_index: Any,
        players: tuple[Player, ...],
        lines: tuple[Line, ...],
    ) -> Race:
        return Race(
            race_id=self._required_text(row, "race_id", "races", row_index),
            race_date=self._optional_date(row, "race_date", "races", row_index),
            venue=self._required_text(row, "venue", "races", row_index),
            race_number=self._required_int(row, "race_number", "races", row_index),
            grade_category=self._required_text(row, "grade_category", "races", row_index),
            race_name=self._optional_text(row, "race_name"),
            distance_m=self._optional_int(row, "distance_m", "races", row_index),
            weather=self._optional_text(row, "weather"),
            track_condition=self._optional_text(row, "track_condition"),
            players=players,
            lines=lines,
        )

    def _build_player(self, row: pd.Series, row_index: Any) -> Player:
        leg_type = self._optional_text(row, "leg_type")
        ability = Ability(
            leg_type=leg_type,
            win_rate=self._optional_float(row, "win_rate", "entries", row_index),
            place_rate=self._optional_float(row, "place_rate", "entries", row_index),
            b_count=self._optional_int(row, "b_count", "entries", row_index),
            h_count=self._optional_int(row, "h_count", "entries", row_index),
            s_count=self._optional_int(row, "s_count", "entries", row_index),
        )
        condition = Condition(
            recent_score=self._optional_float(row, "recent_score", "entries", row_index),
            condition_note=self._optional_text(row, "note"),
        )
        return Player(
            player_id=self._required_text(row, "player_id", "entries", row_index),
            name=self._required_text(row, "player_name", "entries", row_index),
            prefecture=self._required_text(row, "prefecture", "entries", row_index),
            bike_number=self._required_int(row, "bike_number", "entries", row_index),
            frame_number=self._optional_int(row, "frame_number", "entries", row_index),
            age=self._optional_int(row, "age", "entries", row_index),
            class_name=self._optional_text(row, "class_name"),
            leg_type=leg_type,
            line_group=self._optional_text(row, "line_group"),
            line_position=self._optional_text(row, "line_position"),
            ability=ability,
            condition=condition,
        )

    def _build_lines(
        self,
        race_id: str,
        race_row: pd.Series,
        players: tuple[Player, ...],
    ) -> tuple[Line, ...]:
        grade_category = self._optional_text(race_row, "grade_category")
        if grade_category == "ガールズ":
            return tuple()

        line_groups = sorted(
            {
                player.line_group
                for player in players
                if player.line_group is not None and player.line_group != "solo"
            }
        )
        lines: list[Line] = []
        for line_group in line_groups:
            line_players = tuple(player for player in players if player.line_group == line_group)
            lines.append(
                Line(
                    line_id=line_group,
                    race_id=race_id,
                    players=line_players,
                    leader=self._player_by_position(line_players, "先頭"),
                    second=self._player_by_position(line_players, "番手"),
                    third=self._player_by_position(line_players, "三番手"),
                    is_solo=False,
                    has_seri=False,
                    line_size=len(line_players),
                )
            )
        for player in players:
            if player.line_group == "solo":
                lines.append(
                    Line(
                        line_id=f"solo:{player.player_id}",
                        race_id=race_id,
                        players=(player,),
                        leader=player,
                        is_solo=True,
                        line_size=1,
                    )
                )
        return tuple(lines)

    @staticmethod
    def _player_by_position(players: tuple[Player, ...], position: str) -> Player | None:
        for player in players:
            if player.line_position == position:
                return player
        return None

    def _ensure_required_columns(
        self,
        data: pd.DataFrame,
        file_name: str,
        required_columns: tuple[str, ...],
    ) -> None:
        missing = [column for column in required_columns if column not in data.columns]
        if missing:
            raise DomainConversionError(
                f"{file_name} is missing required column(s): {', '.join(missing)}"
            )

    def _ensure_entries_reference_known_races(
        self,
        entries: pd.DataFrame,
        known_race_ids: set[str],
    ) -> None:
        for row_index, row in entries.iterrows():
            race_id = self._required_text(row, "race_id", "entries", row_index)
            if race_id not in known_race_ids:
                raise DomainConversionError(
                    f"entries row {row_index} references unknown race_id: {race_id}"
                )

    def _race_ids(self, races: pd.DataFrame) -> set[str]:
        ids: set[str] = set()
        for row_index, row in races.iterrows():
            ids.add(self._required_text(row, "race_id", "races", row_index))
        return ids

    def _required_text(
        self,
        row: pd.Series,
        column: str,
        file_name: str,
        row_index: Any,
    ) -> str:
        value = row.get(column)
        if self._is_missing(value):
            raise DomainConversionError(
                f"{file_name} row {row_index} is missing required value: {column}"
            )
        return str(value)

    def _required_int(
        self,
        row: pd.Series,
        column: str,
        file_name: str,
        row_index: Any,
    ) -> int:
        value = row.get(column)
        if self._is_missing(value):
            raise DomainConversionError(
                f"{file_name} row {row_index} is missing required value: {column}"
            )
        return self._to_int(value, file_name, row_index, column)

    def _optional_text(self, row: pd.Series, column: str) -> str | None:
        value = row.get(column)
        if self._is_missing(value):
            return None
        return str(value)

    def _optional_int(
        self,
        row: pd.Series,
        column: str,
        file_name: str,
        row_index: Any,
    ) -> int | None:
        value = row.get(column)
        if self._is_missing(value):
            return None
        return self._to_int(value, file_name, row_index, column)

    def _optional_float(
        self,
        row: pd.Series,
        column: str,
        file_name: str,
        row_index: Any,
    ) -> float | None:
        value = row.get(column)
        if self._is_missing(value):
            return None
        try:
            return float(value)
        except (TypeError, ValueError) as exc:
            raise DomainConversionError(
                f"{file_name} row {row_index} has invalid float for {column}: {value}"
            ) from exc

    def _optional_date(
        self,
        row: pd.Series,
        column: str,
        file_name: str,
        row_index: Any,
    ) -> date | None:
        value = row.get(column)
        if self._is_missing(value):
            return None
        parsed = pd.to_datetime(value, format="%Y-%m-%d", errors="coerce")
        if pd.isna(parsed):
            raise DomainConversionError(
                f"{file_name} row {row_index} has invalid date for {column}: {value}"
            )
        return parsed.date()

    def _to_int(self, value: Any, file_name: str, row_index: Any, column: str) -> int:
        try:
            number = float(value)
        except (TypeError, ValueError) as exc:
            raise DomainConversionError(
                f"{file_name} row {row_index} has invalid integer for {column}: {value}"
            ) from exc
        if not number.is_integer():
            raise DomainConversionError(
                f"{file_name} row {row_index} has invalid integer for {column}: {value}"
            )
        return int(number)

    @staticmethod
    def _is_missing(value: Any) -> bool:
        return pd.isna(value) or str(value).strip() == ""

