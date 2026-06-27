"""CSV readers for the initial YKP data files."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

import pandas as pd


class CsvReaderError(ValueError):
    """Raised when a CSV file cannot be read as a YKP input file."""


@dataclass(frozen=True)
class CsvReadResult:
    """A loaded CSV file and its row count."""

    name: str
    path: Path
    data: pd.DataFrame

    @property
    def row_count(self) -> int:
        """Return the number of rows loaded from the CSV file."""
        return len(self.data)


REQUIRED_COLUMNS: dict[str, tuple[str, ...]] = {
    "races": ("race_id", "race_date", "venue", "race_number", "grade_category"),
    "entries": ("race_id", "player_id", "bike_number", "player_name", "prefecture"),
    "results": (
        "race_id",
        "first_player_id",
        "second_player_id",
        "third_player_id",
        "result_order",
    ),
}


class CsvReader:
    """Read and validate the three initial YKP CSV files."""

    def read_races(self, path: str | Path) -> CsvReadResult:
        """Read `races.csv`."""
        return self._read_csv("races", path)

    def read_entries(self, path: str | Path) -> CsvReadResult:
        """Read `entries.csv`."""
        return self._read_csv("entries", path)

    def read_results(self, path: str | Path) -> CsvReadResult:
        """Read `results.csv`."""
        return self._read_csv("results", path)

    def _read_csv(self, name: str, path: str | Path) -> CsvReadResult:
        csv_path = Path(path)
        self._ensure_file_exists(csv_path)

        data = pd.read_csv(csv_path)
        self._ensure_required_columns(name, data.columns)

        return CsvReadResult(name=name, path=csv_path, data=data)

    @staticmethod
    def _ensure_file_exists(path: Path) -> None:
        if not path.exists():
            raise FileNotFoundError(f"CSV file not found: {path}")
        if not path.is_file():
            raise CsvReaderError(f"CSV path is not a file: {path}")

    @staticmethod
    def _ensure_required_columns(name: str, columns: Iterable[str]) -> None:
        required = REQUIRED_COLUMNS[name]
        actual = set(columns)
        missing = [column for column in required if column not in actual]

        if missing:
            missing_text = ", ".join(missing)
            required_text = ", ".join(required)
            raise CsvReaderError(
                f"{name}.csv is missing required column(s): {missing_text}. "
                f"Required columns: {required_text}"
            )

