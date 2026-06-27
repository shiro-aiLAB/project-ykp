from pathlib import Path

import pytest

from ykp.cli import run_sample


def test_run_sample_prints_simulation_report(capsys: pytest.CaptureFixture[str], tmp_path: Path) -> None:
    write_sample_csvs(tmp_path)

    reports = run_sample(sample_dir=tmp_path)

    output = capsys.readouterr().out
    assert len(reports) == 1
    assert "Validation: 0 error(s)" in output
    assert "# Race Simulation Report" in output
    assert "## 主導権候補" in output
    assert "## 展開予想" in output
    assert "### 赤板" in output
    assert "### ゴール" in output


def test_run_sample_exits_when_validation_has_errors(
    capsys: pytest.CaptureFixture[str],
    tmp_path: Path,
) -> None:
    write_sample_csvs(tmp_path, invalid_entry_race_id=True)

    with pytest.raises(SystemExit) as exc_info:
        run_sample(sample_dir=tmp_path)

    output = capsys.readouterr().out
    assert exc_info.value.code == 1
    assert "Validation: 2 error(s)" in output
    assert "ERROR_UNKNOWN_RACE_ID" in output
    assert "# Race Simulation Report" not in output


def write_sample_csvs(sample_dir: Path, invalid_entry_race_id: bool = False) -> None:
    sample_dir.mkdir(parents=True, exist_ok=True)
    race_id = "race-1"
    entry_race_id = "missing-race" if invalid_entry_race_id else race_id

    (sample_dir / "races.csv").write_text(
        "\n".join(
            [
                "race_id,race_date,venue,race_number,grade_category,source",
                f"{race_id},2026-06-28,東京,1,S級,unit-test",
            ]
        ),
        encoding="utf-8",
    )
    (sample_dir / "entries.csv").write_text(
        "\n".join(
            [
                (
                    "race_id,player_id,bike_number,player_name,prefecture,"
                    "line_group,line_position,b_count,h_count,recent_score"
                ),
                f"{entry_race_id},p1,1,選手1,東京,1,先頭,10,4,82.0",
                f"{entry_race_id},p2,2,選手2,東京,1,番手,2,1,78.0",
            ]
        ),
        encoding="utf-8",
    )
