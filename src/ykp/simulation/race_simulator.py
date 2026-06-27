"""Minimal rule-based race simulator."""

from __future__ import annotations

from ykp.domain import Candidate, Player, Race, SimulationResult


class RaceSimulator:
    """Simulate race development from a Race domain object."""

    def simulate(self, race: Race) -> SimulationResult:
        """Return a minimal rule-based SimulationResult."""

        insufficient_data_reasons = self._insufficient_data_reasons(race)
        dominant_candidates = self._dominant_candidates(race)
        line_settlement_score = self._line_settlement_score(race)
        confidence_score = self._confidence_score(
            dominant_candidates=dominant_candidates,
            line_settlement_score=line_settlement_score,
            insufficient_data_count=len(insufficient_data_reasons),
        )

        return SimulationResult(
            race_id=race.race_id,
            grade_category=race.grade_category,
            dominant_candidates=dominant_candidates,
            line_settlement_score=line_settlement_score,
            first_candidates=dominant_candidates,
            development_comment=self._development_comment(
                race=race,
                dominant_candidates=dominant_candidates,
                line_settlement_score=line_settlement_score,
            ),
            confidence_score=confidence_score,
            insufficient_data_reasons=insufficient_data_reasons,
        )

    def _dominant_candidates(self, race: Race) -> tuple[Candidate, ...]:
        players = self._dominant_candidate_pool(race)
        if not players:
            return ()

        max_b_count = max(self._b_count(player) for player in players)
        leaders = tuple(
            player for player in players if self._b_count(player) == max_b_count
        )
        return tuple(
            Candidate(
                player_id=player.player_id,
                score=self._dominant_score(player=player, max_b_count=max_b_count),
                reason=self._dominant_reason(player=player),
            )
            for player in leaders
        )

    def _dominant_candidate_pool(self, race: Race) -> tuple[Player, ...]:
        line_leaders = tuple(line.leader for line in race.lines if line.leader is not None)
        if line_leaders:
            return line_leaders
        return race.players

    def _line_settlement_score(self, race: Race) -> float:
        if not race.lines or not race.players or race.grade_category == "ガールズ":
            return 0.0

        max_line_size = max(
            self._line_size(line_players=len(line.players), line_size=line.line_size)
            for line in race.lines
        )
        return self._clamp(max_line_size / len(race.players))

    def _confidence_score(
        self,
        dominant_candidates: tuple[Candidate, ...],
        line_settlement_score: float,
        insufficient_data_count: int,
    ) -> float:
        score = 0.3
        if dominant_candidates:
            score += 0.35
        score += line_settlement_score * 0.25
        score -= insufficient_data_count * 0.05
        return self._clamp(score)

    def _development_comment(
        self,
        race: Race,
        dominant_candidates: tuple[Candidate, ...],
        line_settlement_score: float,
    ) -> str:
        if not dominant_candidates:
            return "主導権候補を判定できません。"

        player_ids = ", ".join(candidate.player_id for candidate in dominant_candidates)
        if race.grade_category == "ガールズ":
            return f"ガールズは個人戦として扱い、B回数から {player_ids} を主導権候補とします。"

        if race.lines:
            return (
                f"ライン先頭のB回数を比較し、{player_ids} を主導権候補とします。"
                f"ライン決着スコアは {line_settlement_score:.2f} です。"
            )

        return f"ライン情報が不足しているため、出走選手のB回数から {player_ids} を主導権候補とします。"

    def _insufficient_data_reasons(self, race: Race) -> tuple[str, ...]:
        reasons: list[str] = []
        if race.grade_category == "ガールズ":
            reasons.append("ガールズは通常のライン前提では評価しません。")

        if race.grade_category != "ガールズ":
            missing_line_group_count = sum(
                1 for player in race.players if player.line_group is None
            )
            if missing_line_group_count:
                reasons.append(f"line_group が欠損している選手が {missing_line_group_count} 名います。")

        missing_b_count = sum(1 for player in race.players if player.ability.b_count is None)
        if missing_b_count:
            reasons.append(f"B回数が欠損している選手が {missing_b_count} 名います。")

        return tuple(reasons)

    def _dominant_score(self, player: Player, max_b_count: int) -> float:
        b_count = self._b_count(player)
        if max_b_count <= 0:
            return 0.4
        return self._clamp((b_count / max_b_count) * 0.8 + 0.2)

    def _dominant_reason(self, player: Player) -> str:
        return f"B回数 {self._b_count(player)} を評価"

    def _b_count(self, player: Player) -> int:
        return player.ability.b_count or 0

    def _line_size(self, line_players: int, line_size: int | None) -> int:
        return line_size if line_size is not None else line_players

    def _clamp(self, value: float) -> float:
        return max(0.0, min(1.0, round(value, 4)))
