from pathlib import Path

import pandas as pd
import pytest

from ykp.io.csv_reader import CsvReader, CsvReaderError


SAMPLE_DIR = Path(__file__).resolve().parents[1] / "data" / "sample"


def test_read_races_csv() -> None:
    result = CsvReader().read_races(SAMPLE_DIR / "races.csv")

    assert result.name == "races"
    assert result.row_count == 2
    assert "race_id" in result.data.columns


def test_read_entries_csv() -> None:
    result = CsvReader().read_entries(SAMPLE_DIR / "entries.csv")

    assert result.name == "entries"
    assert result.row_count == 6
    assert "player_id" in result.data.columns


def test_read_results_csv() -> None:
    result = CsvReader().read_results(SAMPLE_DIR / "results.csv")

    assert result.name == "results"
    assert result.row_count == 2
    assert "result_order" in result.data.columns


def test_missing_required_column_raises_error(tmp_path: Path) -> None:
    invalid_path = tmp_path / "races.csv"
    pd.DataFrame(
        [
            {
                "race_id": "2026-06-27_yashiro_10",
                "race_date": "2026-06-27",
                "venue": "弥代",
                "race_number": 10,
            }
        ]
    ).to_csv(invalid_path, index=False)

    with pytest.raises(CsvReaderError, match="grade_category"):
        CsvReader().read_races(invalid_path)


def test_missing_file_raises_error(tmp_path: Path) -> None:
    missing_path = tmp_path / "missing.csv"

    with pytest.raises(FileNotFoundError, match="CSV file not found"):
        CsvReader().read_races(missing_path)

