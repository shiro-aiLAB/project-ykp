from dataclasses import FrozenInstanceError
from datetime import date

import pytest

from ykp.domain import (
    Ability,
    Candidate,
    Condition,
    Evaluation,
    Line,
    PhaseComment,
    Player,
    Prediction,
    PredictionDetail,
    Race,
    Reflection,
    SimulationResult,
)


def test_player_related_dataclasses_can_be_created() -> None:
    ability = Ability(leg_type="逃げ", win_rate=0.2, b_count=10)
    condition = Condition(recent_score=88.5, recent_finishes=("1", "2", "3"))
    player = Player(
        player_id="sato_taro_tokyo_19900101",
        name="佐藤太郎",
        prefecture="東京",
        bike_number=1,
        class_name="A級",
        leg_type="逃げ",
        line_group="L1",
        line_position="先頭",
        ability=ability,
        condition=condition,
    )

    assert player.ability is ability
    assert player.condition is condition
    assert player.bike_number == 1
    assert isinstance(player.ability.b_count, int)


def test_race_and_line_dataclasses_can_be_created() -> None:
    player = Player(
        player_id="sato_taro_tokyo_19900101",
        name="佐藤太郎",
        prefecture="東京",
        bike_number=1,
    )
    line = Line(
        line_id="L1",
        race_id="2026-06-27_yashiro_10",
        players=(player,),
        leader=player,
        line_size=1,
    )
    race = Race(
        race_id="2026-06-27_yashiro_10",
        race_date=date(2026, 6, 27),
        venue="弥代",
        race_number=10,
        grade_category="A級",
        players=(player,),
        lines=(line,),
    )

    assert race.players == (player,)
    assert race.lines == (line,)
    assert isinstance(race.race_date, date)


def test_prediction_dataclass_can_be_created() -> None:
    detail = PredictionDetail(
        player_id="sato_taro_tokyo_19900101",
        rank=1,
        score=91.2,
        reasoning="先行力を評価",
    )
    prediction = Prediction(
        prediction_id="pred-001",
        race_id="2026-06-27_yashiro_10",
        model_category="A級",
        model_version="rules-v0",
        prediction_type="top_rank",
        predicted_order="1-2-3",
        confidence=0.7,
        details=(detail,),
    )

    assert prediction.details[0].rank == 1
    assert isinstance(prediction.confidence, float)


def test_simulation_result_dataclass_can_be_created() -> None:
    candidate = Candidate(
        player_id="sato_taro_tokyo_19900101",
        score=0.8,
        reason="B回数が多い",
    )
    phase_comment = PhaseComment(
        phase="打鐘",
        comment="L1が主導権を取りそう",
        related_player_ids=("sato_taro_tokyo_19900101",),
        related_line_groups=("L1",),
    )
    result = SimulationResult(
        race_id="2026-06-27_yashiro_10",
        grade_category="A級",
        dominant_candidates=(candidate,),
        phase_comments=(phase_comment,),
        line_settlement_score=0.6,
        first_candidates=(candidate,),
        confidence_score=0.7,
    )

    assert result.dominant_candidates[0].score == 0.8
    assert result.phase_comments[0].phase == "打鐘"
    assert isinstance(result.line_settlement_score, float)


def test_evaluation_and_reflection_dataclasses_can_be_created() -> None:
    evaluation = Evaluation(
        evaluation_id="eval-001",
        race_id="2026-06-27_yashiro_10",
        prediction_id="pred-001",
        simulation_id="sim-001",
        is_hit=True,
        hit_type="top_hit",
    )
    reflection = Reflection(
        reflection_id="ref-001",
        race_id="2026-06-27_yashiro_10",
        prediction_id="pred-001",
        evaluation_id="eval-001",
        grade_category="A級",
        failure_reason="DEVELOPMENT_MISMATCH",
        detail="展開読みの検証メモ",
    )

    assert evaluation.is_hit is True
    assert reflection.evaluation_id == evaluation.evaluation_id


def test_domain_models_are_frozen() -> None:
    player = Player(
        player_id="sato_taro_tokyo_19900101",
        name="佐藤太郎",
        prefecture="東京",
        bike_number=1,
    )

    with pytest.raises(FrozenInstanceError):
        player.name = "変更不可"

