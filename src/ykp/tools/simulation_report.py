"""Format simulation results as human-readable Markdown."""

from __future__ import annotations

from ykp.domain import Candidate, SimulationResult


def format_simulation_report(result: SimulationResult) -> str:
    """Convert a SimulationResult into a Markdown report."""

    sections = [
        "# Race Simulation Report",
        "",
        f"- race_id: {result.race_id}",
        f"- grade_category: {result.grade_category}",
        "",
        "## 主導権候補",
        _format_candidates(result.dominant_candidates),
        "",
        "## 理由",
        _format_reasons(result.dominant_candidates),
        "",
        "## ライン決着",
        _format_score(result.line_settlement_score),
        "",
        "## 番手差し",
        _format_score(result.second_position_win_score),
        "",
        "## 荒れスコア",
        _format_score(result.upset_score),
        "",
        "## 展開予想",
        _format_phase_comments(result),
    ]

    if result.insufficient_data_reasons:
        sections.extend(
            [
                "",
                "## 情報不足",
                _format_insufficient_data(result.insufficient_data_reasons),
            ]
        )

    return "\n".join(sections).strip() + "\n"


def _format_candidates(candidates: tuple[Candidate, ...]) -> str:
    if not candidates:
        return "なし"
    return "\n".join(f"- {candidate.player_id}" for candidate in candidates)


def _format_reasons(candidates: tuple[Candidate, ...]) -> str:
    reasons = [
        f"- {candidate.player_id}: {candidate.reason}"
        for candidate in candidates
        if candidate.reason
    ]
    if not reasons:
        return "理由なし"
    return "\n".join(reasons)


def _format_score(score: float | None) -> str:
    if score is None:
        return "未計算"
    return f"{score:.2f}"


def _format_phase_comments(result: SimulationResult) -> str:
    if not result.phase_comments:
        return result.development_comment or "展開コメントなし"

    lines: list[str] = []
    for phase_comment in result.phase_comments:
        lines.extend(
            [
                f"### {phase_comment.phase}",
                phase_comment.comment,
                "",
            ]
        )

    return "\n".join(lines).strip()


def _format_insufficient_data(reasons: tuple[str, ...]) -> str:
    return "\n".join(f"- {reason}" for reason in reasons)
