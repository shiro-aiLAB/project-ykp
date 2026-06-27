"""Minimal rule-based race simulator."""

from __future__ import annotations

from ykp.domain import Candidate, PhaseComment, Player, Race, SimulationResult


class RaceSimulator:
    """Simulate race development from a Race domain object."""

    def simulate(self, race: Race) -> SimulationResult:
        """Return a minimal rule-based SimulationResult."""

        insufficient_data_reasons = self._insufficient_data_reasons(race)
        dominant_candidates = self._dominant_candidates(race)
        line_settlement_score = self._line_settlement_score(race)
        second_candidates = self._second_candidates(race)
        second_position_win_score = self._second_position_win_score(second_candidates)
        makuri_success_score = self._makuri_success_score(race)
        upset_score = self._upset_score(race)
        confidence_score = self._confidence_score(
            dominant_candidates=dominant_candidates,
            line_settlement_score=line_settlement_score,
            second_position_win_score=second_position_win_score,
            insufficient_data_count=len(insufficient_data_reasons),
        )

        return SimulationResult(
            race_id=race.race_id,
            grade_category=race.grade_category,
            dominant_candidates=dominant_candidates,
            phase_comments=self._phase_comments(
                race=race,
                dominant_candidates=dominant_candidates,
                second_candidates=second_candidates,
                line_settlement_score=line_settlement_score,
                upset_score=upset_score,
            ),
            line_settlement_score=line_settlement_score,
            second_position_win_score=second_position_win_score,
            makuri_success_score=makuri_success_score,
            upset_score=upset_score,
            first_candidates=dominant_candidates,
            second_candidates=second_candidates,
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

        max_movement_score = max(self._movement_score(player) for player in players)
        leaders = tuple(
            player
            for player in players
            if self._movement_score(player) == max_movement_score
        )
        return tuple(
            Candidate(
                player_id=player.player_id,
                score=self._dominant_score(
                    player=player,
                    max_movement_score=max_movement_score,
                    grade_category=race.grade_category,
                ),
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

    def _second_candidates(self, race: Race) -> tuple[Candidate, ...]:
        if race.grade_category == "ガールズ":
            return ()

        candidates: list[Candidate] = []
        for line in race.lines:
            if line.second is None:
                continue

            candidates.append(
                Candidate(
                    player_id=line.second.player_id,
                    score=self._second_candidate_score(
                        race=race,
                        line_second=line.second,
                        line_size=line.line_size,
                        line_player_count=len(line.players),
                        leader=line.leader,
                    ),
                    reason=self._second_reason(line.second),
                )
            )

        return tuple(
            sorted(candidates, key=lambda candidate: candidate.score, reverse=True)
        )

    def _second_position_win_score(
        self, second_candidates: tuple[Candidate, ...]
    ) -> float:
        if not second_candidates:
            return 0.0
        return max(candidate.score for candidate in second_candidates)

    def _second_candidate_score(
        self,
        race: Race,
        line_second: Player,
        line_size: int | None,
        line_player_count: int,
        leader: Player | None,
    ) -> float:
        player_count = len(race.players) or 1
        size_score = self._line_size(
            line_players=line_player_count,
            line_size=line_size,
        ) / player_count
        recent_score = self._recent_score(line_second)
        leader_score = self._movement_score(leader) / self._max_movement_score(race)
        category_bonus = 0.08 if race.grade_category == "S級" else 0.0
        score = 0.25 + size_score * 0.25 + recent_score * 0.2 + leader_score * 0.2
        return self._clamp(score + category_bonus)

    def _makuri_success_score(self, race: Race) -> float:
        score = 0.2
        if race.grade_category == "S級":
            score += 0.1
        if race.grade_category == "チャレンジ":
            score -= 0.03
        if race.grade_category == "ガールズ":
            score += 0.05
        return self._clamp(score)

    def _upset_score(self, race: Race) -> float:
        score = 0.2
        if race.grade_category == "チャレンジ":
            score += 0.15
        if race.grade_category == "ガールズ":
            score += 0.05
        if any(player.line_group is None for player in race.players):
            score += 0.1
        if not race.lines:
            score += 0.05
        return self._clamp(score)

    def _confidence_score(
        self,
        dominant_candidates: tuple[Candidate, ...],
        line_settlement_score: float,
        second_position_win_score: float,
        insufficient_data_count: int,
    ) -> float:
        score = 0.3
        if dominant_candidates:
            score += 0.35
        score += line_settlement_score * 0.25
        score += second_position_win_score * 0.1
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
            return f"ガールズは個人戦として扱い、B/H回数から {player_ids} を主導権候補とします。"

        if race.lines:
            return (
                f"ライン先頭のB/H回数を比較し、{player_ids} を主導権候補とします。"
                f"ライン決着スコアは {line_settlement_score:.2f} です。"
            )

        return f"ライン情報が不足しているため、出走選手のB/H回数から {player_ids} を主導権候補とします。"

    def _phase_comments(
        self,
        race: Race,
        dominant_candidates: tuple[Candidate, ...],
        second_candidates: tuple[Candidate, ...],
        line_settlement_score: float,
        upset_score: float,
    ) -> tuple[PhaseComment, ...]:
        dominant_player_ids = tuple(
            candidate.player_id for candidate in dominant_candidates
        )
        second_player_ids = tuple(candidate.player_id for candidate in second_candidates)
        dominant_label = ", ".join(dominant_player_ids) if dominant_player_ids else "不明"
        second_label = ", ".join(second_player_ids) if second_player_ids else "不明"
        related_line_groups = tuple(
            line.line_id for line in race.lines if line.leader is not None
        )

        if race.grade_category == "ガールズ":
            return (
                PhaseComment(
                    phase="赤板",
                    comment=f"ガールズは個人戦として扱い、B/H回数から {dominant_label} の動きを見ます。",
                    related_player_ids=dominant_player_ids,
                ),
                PhaseComment(
                    phase="打鐘",
                    comment="通常のライン前提ではなく、各選手の仕掛けタイミングを見ます。",
                    related_player_ids=dominant_player_ids,
                ),
                PhaseComment(
                    phase="最終バック",
                    comment="ライン決着ではなく、先行力と捲りの届きやすさを見ます。",
                    related_player_ids=dominant_player_ids,
                ),
                PhaseComment(
                    phase="4角",
                    comment="個人の位置取りと直線の伸びを重視します。",
                    related_player_ids=dominant_player_ids,
                ),
                PhaseComment(
                    phase="ゴール",
                    comment=f"主導権候補は {dominant_label}、荒れやすさスコアは {upset_score:.2f} です。",
                    related_player_ids=dominant_player_ids,
                ),
            )

        return (
            PhaseComment(
                phase="赤板",
                comment=f"B/H回数から {dominant_label} が早めに動く候補です。",
                related_player_ids=dominant_player_ids,
                related_line_groups=related_line_groups,
            ),
            PhaseComment(
                phase="打鐘",
                comment=f"主導権候補 {dominant_label} と番手 {second_label} の並びを見ます。",
                related_player_ids=dominant_player_ids + second_player_ids,
                related_line_groups=related_line_groups,
            ),
            PhaseComment(
                phase="最終バック",
                comment=f"ライン決着スコアは {line_settlement_score:.2f} です。",
                related_player_ids=dominant_player_ids,
                related_line_groups=related_line_groups,
            ),
            PhaseComment(
                phase="4角",
                comment=f"番手候補 {second_label} の差し込みを見ます。",
                related_player_ids=second_player_ids,
                related_line_groups=related_line_groups,
            ),
            PhaseComment(
                phase="ゴール",
                comment=f"主導権候補は {dominant_label}、荒れやすさスコアは {upset_score:.2f} です。",
                related_player_ids=dominant_player_ids,
                related_line_groups=related_line_groups,
            ),
        )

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

        missing_h_count = sum(
            1 for player in race.players if player.ability.h_count is None
        )
        if missing_h_count:
            reasons.append(f"H回数が欠損している選手が {missing_h_count} 名います。")

        return tuple(reasons)

    def _dominant_score(
        self,
        player: Player,
        max_movement_score: float,
        grade_category: str,
    ) -> float:
        movement_score = self._movement_score(player)
        if max_movement_score <= 0:
            return 0.4
        category_bonus = 0.05 if grade_category == "チャレンジ" else 0.0
        return self._clamp(
            (movement_score / max_movement_score) * 0.75 + 0.2 + category_bonus
        )

    def _dominant_reason(self, player: Player) -> str:
        return f"B回数 {self._b_count(player)}、H回数 {self._h_count(player)} を評価"

    def _movement_score(self, player: Player | None) -> float:
        if player is None:
            return 0.0
        return self._b_count(player) * 0.7 + self._h_count(player) * 0.3

    def _max_movement_score(self, race: Race) -> float:
        scores = [self._movement_score(player) for player in race.players]
        return max(scores) if scores else 1.0

    def _b_count(self, player: Player) -> int:
        return player.ability.b_count or 0

    def _h_count(self, player: Player) -> int:
        return player.ability.h_count or 0

    def _recent_score(self, player: Player) -> float:
        if player.condition.recent_score is None:
            return 0.0
        return self._clamp(player.condition.recent_score / 100)

    def _second_reason(self, player: Player) -> str:
        if player.condition.recent_score is None:
            return "番手位置を評価"
        return f"番手位置と recent_score {player.condition.recent_score} を評価"

    def _line_size(self, line_players: int, line_size: int | None) -> int:
        return line_size if line_size is not None else line_players

    def _clamp(self, value: float) -> float:
        return max(0.0, min(1.0, round(value, 4)))
