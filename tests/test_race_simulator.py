from datetime import date

from ykp.domain import Ability, Line, Player, Race, SimulationResult
from ykp.simulation import RaceSimulator


def make_player(
    player_id: str,
    bike_number: int,
    b_count: int | None,
    line_group: str | None = "1",
    line_position: str | None = "先頭",
) -> Player:
    return Player(
        player_id=player_id,
        name=f"選手{player_id}",
        prefecture="東京",
        bike_number=bike_number,
        line_group=line_group,
        line_position=line_position,
        ability=Ability(b_count=b_count),
    )


def make_race(
    players: tuple[Player, ...],
    lines: tuple[Line, ...],
    grade_category: str = "S級",
    race_id: str = "2026-06-27-tokyo-1",
) -> Race:
    return Race(
        race_id=race_id,
        race_date=date(2026, 6, 27),
        venue="東京",
        race_number=1,
        grade_category=grade_category,
        players=players,
        lines=lines,
    )


def test_simulator_returns_dominant_candidate() -> None:
    leader_a = make_player("p1", 1, 12, "1", "先頭")
    second_a = make_player("p2", 2, 1, "1", "番手")
    leader_b = make_player("p3", 3, 5, "2", "先頭")
    race = make_race(
        players=(leader_a, second_a, leader_b),
        lines=(
            Line(line_id="1", race_id="race-1", players=(leader_a, second_a), leader=leader_a, line_size=2),
            Line(line_id="2", race_id="race-1", players=(leader_b,), leader=leader_b, line_size=1),
        ),
        race_id="race-1",
    )

    result = RaceSimulator().simulate(race)

    assert isinstance(result, SimulationResult)
    assert tuple(candidate.player_id for candidate in result.dominant_candidates) == ("p1",)
    assert result.first_candidates == result.dominant_candidates
    assert result.development_comment is not None


def test_line_settlement_score_changes_by_line_size() -> None:
    solo_leader = make_player("p1", 1, 7, "1", "先頭")
    pair_leader = make_player("p2", 2, 7, "1", "先頭")
    pair_second = make_player("p3", 3, 2, "1", "番手")
    solo_member = make_player("p4", 4, 1, "2", "先頭")
    simulator = RaceSimulator()

    solo_result = simulator.simulate(
        make_race(
            players=(solo_leader, pair_second, solo_member),
            lines=(
                Line(
                    line_id="1",
                    race_id="solo",
                    players=(solo_leader,),
                    leader=solo_leader,
                    line_size=1,
                ),
                Line(
                    line_id="2",
                    race_id="solo",
                    players=(pair_second,),
                    leader=pair_second,
                    line_size=1,
                ),
                Line(
                    line_id="3",
                    race_id="solo",
                    players=(solo_member,),
                    leader=solo_member,
                    line_size=1,
                ),
            ),
            race_id="solo",
        )
    )
    pair_result = simulator.simulate(
        make_race(
            players=(pair_leader, pair_second, solo_member),
            lines=(
                Line(
                    line_id="1",
                    race_id="pair",
                    players=(pair_leader, pair_second),
                    leader=pair_leader,
                    line_size=2,
                ),
                Line(
                    line_id="2",
                    race_id="pair",
                    players=(solo_member,),
                    leader=solo_member,
                    line_size=1,
                ),
            ),
            race_id="pair",
        )
    )

    assert pair_result.line_settlement_score > solo_result.line_settlement_score


def test_girls_race_does_not_fail_without_lines() -> None:
    player_a = make_player("p1", 1, 4, None, None)
    player_b = make_player("p2", 2, 9, None, None)
    race = make_race(players=(player_a, player_b), lines=(), grade_category="ガールズ")

    result = RaceSimulator().simulate(race)

    assert result.dominant_candidates[0].player_id == "p2"
    assert result.line_settlement_score == 0.0
    assert any("ガールズ" in reason for reason in result.insufficient_data_reasons)


def test_missing_line_group_does_not_fail() -> None:
    player_a = make_player("p1", 1, 3, None, None)
    player_b = make_player("p2", 2, 8, None, None)
    race = make_race(players=(player_a, player_b), lines=())

    result = RaceSimulator().simulate(race)

    assert result.dominant_candidates[0].player_id == "p2"
    assert result.line_settlement_score == 0.0
    assert any("line_group" in reason for reason in result.insufficient_data_reasons)
