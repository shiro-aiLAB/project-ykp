from pathlib import Path

import pandas as pd
import pytest

from ykp.converters import DomainConversionError, DomainConverter
from ykp.domain import Race
from ykp.io.csv_reader import CsvReader


SAMPLE_DIR = Path(__file__).resolve().parents[1] / "data" / "sample"


def _sample_frames() -> tuple[pd.DataFrame, pd.DataFrame]:
    reader = CsvReader()
    races = reader.read_races(SAMPLE_DIR / "races.csv").data
    entries = reader.read_entries(SAMPLE_DIR / "entries.csv").data
    return races, entries


def test_convert_sample_csv_to_races() -> None:
    races_df, entries_df = _sample_frames()

    races = DomainConverter().convert_races(races_df, entries_df)

    assert len(races) == 2
    assert all(isinstance(race, Race) for race in races)
    assert races[0].race_id == "2026-06-27_yashiro_10"
    assert races[0].race_number == 10


def test_players_are_attached_to_race() -> None:
    races_df, entries_df = _sample_frames()

    races = DomainConverter().convert_races(races_df, entries_df)
    first_race = races[0]

    assert len(first_race.players) == 3
    assert first_race.players[0].player_id == "sato_taro_tokyo_19900101"
    assert first_race.players[0].ability.b_count == 12
    assert first_race.players[0].condition.recent_score == 88.5


def test_lines_are_created_from_line_group_and_position() -> None:
    races_df, entries_df = _sample_frames()

    races = DomainConverter().convert_races(races_df, entries_df)
    first_race = races[0]

    assert {line.line_id for line in first_race.lines} == {"L1", "L2"}
    line_l1 = next(line for line in first_race.lines if line.line_id == "L1")
    assert line_l1.leader is not None
    assert line_l1.leader.player_id == "sato_taro_tokyo_19900101"
    assert line_l1.second is not None
    assert line_l1.second.player_id == "suzuki_jiro_chiba_19920303"


def test_girls_category_does_not_force_lines() -> None:
    races = pd.DataFrame(
        [
            {
                "race_id": "2026-06-27_yashiro_12",
                "race_date": "2026-06-27",
                "venue": "弥代",
                "race_number": 12,
                "grade_category": "ガールズ",
            }
        ]
    )
    entries = pd.DataFrame(
        [
            {
                "race_id": "2026-06-27_yashiro_12",
                "player_id": "girls_001",
                "bike_number": 1,
                "player_name": "女子一号",
                "prefecture": "東京",
                "line_group": "L1",
                "line_position": "先頭",
            }
        ]
    )

    converted = DomainConverter().convert_races(races, entries)

    assert len(converted[0].players) == 1
    assert converted[0].lines == tuple()


def test_missing_line_group_does_not_raise_or_infer_line() -> None:
    races_df, entries_df = _sample_frames()
    entries_df.loc[0, "line_group"] = None

    races = DomainConverter().convert_races(races_df, entries_df)
    first_race = races[0]

    assert len(first_race.players) == 3
    assert first_race.players[0].line_group is None
    assert {line.line_id for line in first_race.lines} == {"L1", "L2"}
    line_l1 = next(line for line in first_race.lines if line.line_id == "L1")
    assert all(player.player_id != "sato_taro_tokyo_19900101" for player in line_l1.players)


def test_unknown_entry_race_id_raises_error() -> None:
    races_df, entries_df = _sample_frames()
    entries_df.loc[0, "race_id"] = "unknown_race"

    with pytest.raises(DomainConversionError, match="unknown race_id"):
        DomainConverter().convert_races(races_df, entries_df)


def test_missing_required_value_raises_error() -> None:
    races_df, entries_df = _sample_frames()
    entries_df.loc[0, "player_id"] = None

    with pytest.raises(DomainConversionError, match="player_id"):
        DomainConverter().convert_races(races_df, entries_df)

