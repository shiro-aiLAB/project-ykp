import pandas as pd

from ykp.validation import DataValidator


def _valid_races() -> pd.DataFrame:
    return pd.DataFrame(
        [
            {
                "race_id": "2026-06-27_yashiro_10",
                "race_date": "2026-06-27",
                "venue": "弥代",
                "race_number": 10,
                "grade_category": "A級",
                "source": "manual_csv",
            }
        ]
    )


def _valid_entries() -> pd.DataFrame:
    return pd.DataFrame(
        [
            {
                "race_id": "2026-06-27_yashiro_10",
                "player_id": "sato_taro_tokyo_19900101",
                "bike_number": 1,
                "player_name": "佐藤太郎",
                "prefecture": "東京",
                "line_group": "L1",
                "line_position": "先頭",
                "recent_score": 88.5,
                "b_count": 12,
                "h_count": 8,
                "s_count": 3,
            },
            {
                "race_id": "2026-06-27_yashiro_10",
                "player_id": "suzuki_jiro_chiba_19920303",
                "bike_number": 2,
                "player_name": "鈴木次郎",
                "prefecture": "千葉",
                "line_group": "L1",
                "line_position": "番手",
                "recent_score": 87.2,
                "b_count": 1,
                "h_count": 2,
                "s_count": 5,
            },
            {
                "race_id": "2026-06-27_yashiro_10",
                "player_id": "tanaka_saburo_osaka_19880505",
                "bike_number": 3,
                "player_name": "田中三郎",
                "prefecture": "大阪",
                "line_group": "L2",
                "line_position": "先頭",
                "recent_score": 86.9,
                "b_count": 6,
                "h_count": 5,
                "s_count": 2,
            },
        ]
    )


def _valid_results() -> pd.DataFrame:
    return pd.DataFrame(
        [
            {
                "race_id": "2026-06-27_yashiro_10",
                "first_player_id": "sato_taro_tokyo_19900101",
                "second_player_id": "suzuki_jiro_chiba_19920303",
                "third_player_id": "tanaka_saburo_osaka_19880505",
                "result_order": "1-2-3",
            }
        ]
    )


def _issue_codes(report) -> set[str]:
    return {issue.code for issue in report.issues}


def test_valid_data_is_valid() -> None:
    report = DataValidator().validate(_valid_races(), _valid_entries(), _valid_results())

    assert report.is_valid is True
    assert report.error_count == 0


def test_missing_race_id_is_error() -> None:
    races = _valid_races()
    races.loc[0, "race_id"] = None

    report = DataValidator().validate(races, _valid_entries(), _valid_results())

    assert report.is_valid is False
    assert "ERROR_MISSING_REQUIRED_VALUE" in _issue_codes(report)


def test_invalid_grade_category_is_error() -> None:
    races = _valid_races()
    races.loc[0, "grade_category"] = "B級"

    report = DataValidator().validate(races, _valid_entries(), _valid_results())

    assert report.is_valid is False
    assert "ERROR_INVALID_CATEGORY" in _issue_codes(report)


def test_unknown_entry_race_id_is_error() -> None:
    entries = _valid_entries()
    entries.loc[0, "race_id"] = "unknown_race"

    report = DataValidator().validate(_valid_races(), entries, _valid_results())

    assert report.is_valid is False
    assert "ERROR_UNKNOWN_RACE_ID" in _issue_codes(report)


def test_duplicate_bike_number_is_error() -> None:
    entries = _valid_entries()
    entries.loc[1, "bike_number"] = 1

    report = DataValidator().validate(_valid_races(), entries, _valid_results())

    assert report.is_valid is False
    assert "ERROR_DUPLICATE_BIKE_NUMBER" in _issue_codes(report)


def test_none_results_is_warning_only() -> None:
    report = DataValidator().validate(_valid_races(), _valid_entries(), None)

    assert report.is_valid is True
    assert report.error_count == 0
    assert report.warning_count == 1
    assert "WARNING_RESULT_NOT_AVAILABLE" in _issue_codes(report)


def test_unknown_result_player_id_is_error() -> None:
    results = _valid_results()
    results.loc[0, "first_player_id"] = "unknown_player"

    report = DataValidator().validate(_valid_races(), _valid_entries(), results)

    assert report.is_valid is False
    assert "ERROR_UNKNOWN_PLAYER_ID" in _issue_codes(report)


def test_missing_line_group_is_warning() -> None:
    entries = _valid_entries()
    entries.loc[0, "line_group"] = None

    report = DataValidator().validate(_valid_races(), entries, _valid_results())

    assert report.is_valid is True
    assert "WARNING_MISSING_OPTIONAL_VALUE" in _issue_codes(report)

