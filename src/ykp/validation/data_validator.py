"""Data quality validator for YKP CSV inputs."""

from __future__ import annotations

import re
from typing import Any

import pandas as pd

from ykp.validation.report import ValidationReport


VALID_GRADE_CATEGORIES = {"S級", "A級", "チャレンジ", "ガールズ"}
RESULT_ORDER_PATTERN = re.compile(r"^\d+-\d+-\d+$")


class DataValidator:
    """Validate races, entries, and optional results data frames."""

    def validate(
        self,
        races: pd.DataFrame,
        entries: pd.DataFrame,
        results: pd.DataFrame | None = None,
    ) -> ValidationReport:
        """Validate CSV data frames and return a report object."""
        report = ValidationReport()
        report.set_rows("races", len(races))
        report.set_rows("entries", len(entries))
        report.set_rows("results", 0 if results is None else len(results))

        self._validate_races(races, report)
        race_ids = self._race_ids(races)

        self._validate_entries(entries, race_ids, report)
        player_ids_by_race = self._player_ids_by_race(entries)

        if results is None or results.empty:
            report.add_issue(
                severity="warning",
                code="WARNING_RESULT_NOT_AVAILABLE",
                file_name="results",
                message="results.csv is not provided or has no rows.",
            )
        else:
            self._validate_results(results, race_ids, player_ids_by_race, report)

        return report

    def _validate_races(self, races: pd.DataFrame, report: ValidationReport) -> None:
        self._check_missing_values(races, "races", "race_id", report)
        self._check_duplicate_values(races, "races", "race_id", report)
        self._check_dates(races, "races", "race_date", report)
        self._check_integer_column(races, "races", "race_number", report)
        self._check_grade_category(races, report)
        self._check_optional_missing(races, "races", "source", report)

    def _validate_entries(
        self,
        entries: pd.DataFrame,
        race_ids: set[str],
        report: ValidationReport,
    ) -> None:
        self._check_unknown_race_ids(entries, "entries", race_ids, report)
        self._check_missing_values(entries, "entries", "player_id", report)
        self._check_duplicate_bike_numbers(entries, report)
        self._check_integer_column(entries, "entries", "bike_number", report)
        self._check_count_columns(entries, report)
        self._check_optional_missing(entries, "entries", "line_group", report)
        self._check_optional_missing(entries, "entries", "line_position", report)
        self._check_optional_missing(entries, "entries", "recent_score", report)

    def _validate_results(
        self,
        results: pd.DataFrame,
        race_ids: set[str],
        player_ids_by_race: dict[str, set[str]],
        report: ValidationReport,
    ) -> None:
        self._check_unknown_race_ids(results, "results", race_ids, report)
        self._check_result_players(results, player_ids_by_race, report)
        self._check_result_player_duplicates(results, report)
        self._check_result_order(results, report)

    def _check_missing_values(
        self,
        data: pd.DataFrame,
        file_name: str,
        column: str,
        report: ValidationReport,
    ) -> None:
        if column not in data.columns:
            report.add_issue(
                severity="error",
                code="ERROR_MISSING_REQUIRED_COLUMN",
                file_name=file_name,
                message=f"{file_name}.{column} is required.",
                column=column,
            )
            return

        for row_index, value in data[column].items():
            if _is_missing(value):
                report.add_issue(
                    severity="error",
                    code="ERROR_MISSING_REQUIRED_VALUE",
                    file_name=file_name,
                    message=f"{file_name}.{column} is missing.",
                    row_index=int(row_index),
                    column=column,
                    race_id=_row_value(data, row_index, "race_id"),
                    player_id=_row_value(data, row_index, "player_id"),
                )

    def _check_duplicate_values(
        self,
        data: pd.DataFrame,
        file_name: str,
        column: str,
        report: ValidationReport,
    ) -> None:
        if column not in data.columns:
            return

        duplicated = data[column].notna() & data[column].astype(str).duplicated(keep=False)
        for row_index in data.index[duplicated]:
            report.add_issue(
                severity="error",
                code="ERROR_DUPLICATE_RACE_ID",
                file_name=file_name,
                message=f"Duplicate {column}: {_row_value(data, row_index, column)}",
                row_index=int(row_index),
                column=column,
                race_id=_row_value(data, row_index, "race_id"),
            )

    def _check_dates(
        self,
        data: pd.DataFrame,
        file_name: str,
        column: str,
        report: ValidationReport,
    ) -> None:
        if column not in data.columns:
            return

        for row_index, value in data[column].items():
            if _is_missing(value):
                continue
            text = str(value)
            parsed = pd.to_datetime(text, format="%Y-%m-%d", errors="coerce")
            if pd.isna(parsed):
                report.add_issue(
                    severity="error",
                    code="ERROR_INVALID_DATE",
                    file_name=file_name,
                    message=f"{file_name}.{column} is not YYYY-MM-DD: {text}",
                    row_index=int(row_index),
                    column=column,
                    race_id=_row_value(data, row_index, "race_id"),
                )

    def _check_integer_column(
        self,
        data: pd.DataFrame,
        file_name: str,
        column: str,
        report: ValidationReport,
    ) -> None:
        if column not in data.columns:
            return

        for row_index, value in data[column].items():
            if _is_missing(value):
                continue
            if not _is_integer_like(value):
                report.add_issue(
                    severity="error",
                    code="ERROR_INVALID_NUMBER",
                    file_name=file_name,
                    message=f"{file_name}.{column} is not an integer: {value}",
                    row_index=int(row_index),
                    column=column,
                    race_id=_row_value(data, row_index, "race_id"),
                    player_id=_row_value(data, row_index, "player_id"),
                )

    def _check_grade_category(
        self,
        races: pd.DataFrame,
        report: ValidationReport,
    ) -> None:
        if "grade_category" not in races.columns:
            return

        for row_index, value in races["grade_category"].items():
            if _is_missing(value):
                continue
            if str(value) not in VALID_GRADE_CATEGORIES:
                report.add_issue(
                    severity="error",
                    code="ERROR_INVALID_CATEGORY",
                    file_name="races",
                    message=f"Unknown grade_category: {value}",
                    row_index=int(row_index),
                    column="grade_category",
                    race_id=_row_value(races, row_index, "race_id"),
                )

    def _check_optional_missing(
        self,
        data: pd.DataFrame,
        file_name: str,
        column: str,
        report: ValidationReport,
    ) -> None:
        if column not in data.columns:
            report.add_issue(
                severity="warning",
                code="WARNING_MISSING_OPTIONAL_COLUMN",
                file_name=file_name,
                message=f"{file_name}.{column} is not provided.",
                column=column,
            )
            return

        for row_index, value in data[column].items():
            if _is_missing(value):
                report.add_issue(
                    severity="warning",
                    code="WARNING_MISSING_OPTIONAL_VALUE",
                    file_name=file_name,
                    message=f"{file_name}.{column} is missing.",
                    row_index=int(row_index),
                    column=column,
                    race_id=_row_value(data, row_index, "race_id"),
                    player_id=_row_value(data, row_index, "player_id"),
                )

    def _check_unknown_race_ids(
        self,
        data: pd.DataFrame,
        file_name: str,
        race_ids: set[str],
        report: ValidationReport,
    ) -> None:
        if "race_id" not in data.columns:
            return

        for row_index, value in data["race_id"].items():
            if _is_missing(value):
                continue
            race_id = str(value)
            if race_id not in race_ids:
                report.add_issue(
                    severity="error",
                    code="ERROR_UNKNOWN_RACE_ID",
                    file_name=file_name,
                    message=f"{file_name}.race_id does not exist in races: {race_id}",
                    row_index=int(row_index),
                    column="race_id",
                    race_id=race_id,
                    player_id=_row_value(data, row_index, "player_id"),
                )

    def _check_duplicate_bike_numbers(
        self,
        entries: pd.DataFrame,
        report: ValidationReport,
    ) -> None:
        if "race_id" not in entries.columns or "bike_number" not in entries.columns:
            return

        duplicated = entries.duplicated(subset=["race_id", "bike_number"], keep=False)
        for row_index in entries.index[duplicated]:
            report.add_issue(
                severity="error",
                code="ERROR_DUPLICATE_BIKE_NUMBER",
                file_name="entries",
                message=(
                    "Duplicate bike_number within race: "
                    f"{_row_value(entries, row_index, 'bike_number')}"
                ),
                row_index=int(row_index),
                column="bike_number",
                race_id=_row_value(entries, row_index, "race_id"),
                player_id=_row_value(entries, row_index, "player_id"),
            )

    def _check_count_columns(
        self,
        entries: pd.DataFrame,
        report: ValidationReport,
    ) -> None:
        for column in ("b_count", "h_count", "s_count"):
            if column not in entries.columns:
                continue
            for row_index, value in entries[column].items():
                if _is_missing(value):
                    continue
                if not _is_integer_like(value) or int(float(value)) < 0:
                    report.add_issue(
                        severity="error",
                        code="ERROR_INVALID_COUNT",
                        file_name="entries",
                        message=f"entries.{column} must be a non-negative integer: {value}",
                        row_index=int(row_index),
                        column=column,
                        race_id=_row_value(entries, row_index, "race_id"),
                        player_id=_row_value(entries, row_index, "player_id"),
                    )

    def _check_result_players(
        self,
        results: pd.DataFrame,
        player_ids_by_race: dict[str, set[str]],
        report: ValidationReport,
    ) -> None:
        for column in ("first_player_id", "second_player_id", "third_player_id"):
            if column not in results.columns:
                continue
            for row_index, player_id in results[column].items():
                race_id = _row_value(results, row_index, "race_id")
                if _is_missing(player_id) or race_id is None:
                    continue
                if str(player_id) not in player_ids_by_race.get(race_id, set()):
                    report.add_issue(
                        severity="error",
                        code="ERROR_UNKNOWN_PLAYER_ID",
                        file_name="results",
                        message=f"{column} does not exist in entries for race {race_id}: {player_id}",
                        row_index=int(row_index),
                        column=column,
                        race_id=race_id,
                        player_id=str(player_id),
                    )

    def _check_result_player_duplicates(
        self,
        results: pd.DataFrame,
        report: ValidationReport,
    ) -> None:
        columns = ["first_player_id", "second_player_id", "third_player_id"]
        if not all(column in results.columns for column in columns):
            return

        for row_index, row in results.iterrows():
            values = [row[column] for column in columns if not _is_missing(row[column])]
            if len(values) != len(set(map(str, values))):
                report.add_issue(
                    severity="error",
                    code="ERROR_DUPLICATE_RESULT_PLAYER",
                    file_name="results",
                    message="Result players must be unique within first, second, and third.",
                    row_index=int(row_index),
                    race_id=_row_value(results, row_index, "race_id"),
                )

    def _check_result_order(
        self,
        results: pd.DataFrame,
        report: ValidationReport,
    ) -> None:
        if "result_order" not in results.columns:
            return

        for row_index, value in results["result_order"].items():
            if _is_missing(value):
                continue
            if RESULT_ORDER_PATTERN.match(str(value)) is None:
                report.add_issue(
                    severity="warning",
                    code="WARNING_INVALID_RESULT_ORDER",
                    file_name="results",
                    message=f"results.result_order has an unexpected format: {value}",
                    row_index=int(row_index),
                    column="result_order",
                    race_id=_row_value(results, row_index, "race_id"),
                )

    @staticmethod
    def _race_ids(races: pd.DataFrame) -> set[str]:
        if "race_id" not in races.columns:
            return set()
        return {str(value) for value in races["race_id"] if not _is_missing(value)}

    @staticmethod
    def _player_ids_by_race(entries: pd.DataFrame) -> dict[str, set[str]]:
        if "race_id" not in entries.columns or "player_id" not in entries.columns:
            return {}

        player_ids_by_race: dict[str, set[str]] = {}
        for _, row in entries.iterrows():
            race_id = row["race_id"]
            player_id = row["player_id"]
            if _is_missing(race_id) or _is_missing(player_id):
                continue
            player_ids_by_race.setdefault(str(race_id), set()).add(str(player_id))
        return player_ids_by_race


def _is_missing(value: Any) -> bool:
    return pd.isna(value) or str(value).strip() == ""


def _row_value(data: pd.DataFrame, row_index: Any, column: str) -> str | None:
    if column not in data.columns:
        return None
    value = data.at[row_index, column]
    if _is_missing(value):
        return None
    return str(value)


def _is_integer_like(value: Any) -> bool:
    try:
        number = float(value)
    except (TypeError, ValueError):
        return False
    return number.is_integer()

