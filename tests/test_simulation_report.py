from ykp.domain import Candidate, PhaseComment, SimulationResult
from ykp.tools import format_simulation_report


def test_format_simulation_report_returns_markdown() -> None:
    result = SimulationResult(
        race_id="race-1",
        grade_category="S級",
        dominant_candidates=(
            Candidate(player_id="2番", score=0.91, reason="B回数が高くライン先頭。"),
        ),
        line_settlement_score=0.82,
        second_position_win_score=0.61,
        upset_score=0.23,
        phase_comments=(
            PhaseComment(phase="赤板", comment="2番が早めに動く可能性があります。"),
            PhaseComment(phase="打鐘", comment="2番ラインが主導権を取りに行きます。"),
            PhaseComment(phase="最終バック", comment="ラインで残る展開を見ます。"),
            PhaseComment(phase="4角", comment="番手差しの余地があります。"),
            PhaseComment(phase="ゴール", comment="ライン決着寄りの見立てです。"),
        ),
    )

    report = format_simulation_report(result)

    assert report.startswith("# Race Simulation Report")
    assert "## 主導権候補" in report
    assert "- 2番" in report
    assert "B回数が高くライン先頭。" in report
    assert "## ライン決着\n0.82" in report
    assert "## 番手差し\n0.61" in report
    assert "## 荒れスコア\n0.23" in report
    assert "### 赤板" in report
    assert "### 打鐘" in report
    assert "### 最終バック" in report
    assert "### 4角" in report
    assert "### ゴール" in report


def test_format_simulation_report_does_not_show_prediction_rankings() -> None:
    result = SimulationResult(
        race_id="race-2",
        grade_category="A級",
        first_candidates=(
            Candidate(player_id="1番", score=0.7, reason="Predictionではない候補"),
        ),
    )

    report = format_simulation_report(result)

    assert "first_candidates" not in report
    assert "Prediction" not in report
    assert "買い目" not in report
    assert "1番" not in report


def test_format_simulation_report_handles_missing_scores_and_comments() -> None:
    result = SimulationResult(
        race_id="race-3",
        grade_category="ガールズ",
        development_comment="ガールズは個人戦として見ます。",
        insufficient_data_reasons=("line_group は評価対象外です。",),
    )

    report = format_simulation_report(result)

    assert "## 主導権候補\nなし" in report
    assert "## ライン決着\n未計算" in report
    assert "ガールズは個人戦として見ます。" in report
    assert "## 情報不足" in report
    assert "- line_group は評価対象外です。" in report
