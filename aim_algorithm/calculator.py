from __future__ import annotations

import math
from typing import List, Tuple

from .models import MatchStats, AIMResult, Driver
from .coaching import generate_coaching_notes


def _clamp(value: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, value))


def _safe(value: float | None, default: float = 0.0) -> float:
    return default if value is None else value


def _normalize_rate(value: float | None, low: float, high: float) -> float:
    """
    Roughly map a rate into [-1, 1] where:
    - low  ~ -0.75
    - high ~ +0.75
    with a soft clamp.
    """
    if value is None:
        return 0.0
    if high == low:
        return 0.0
    mid = 0.5 * (low + high)
    norm = (value - mid) / (high - low)
    return _clamp(norm * 1.5, -1.0, 1.0)


def _invert_rate(value: float | None, low: float, high: float) -> float:
    """
    For things like early-death-rate where lower is better.
    We flip the sign of the normalized value.
    """
    if value is None:
        return 0.0
    return -_normalize_rate(value, low, high)


def _compute_role_anchor(stats: MatchStats) -> Tuple[float, Driver]:
    """
    Compute the primary role anchor score and its driver description.
    """
    role = stats.role

    if role == "duelist":
        score = _normalize_rate(stats.first_blood_participation, low=0.12, high=0.35)
        desc = "How often you're involved in opening duels. High FBP usually means you're actually taking space."
        name = "Role anchor: Duelist FBP"
    elif role == "initiator":
        score = _normalize_rate(stats.assists_per_round, low=0.10, high=0.28)
        desc = "Assists per round. Good initiators farm safe assists instead of ego-swinging for topfrag."
        name = "Role anchor: Initiator APR"
    elif role == "controller":
        score = _normalize_rate(stats.vision_control_score, low=0.10, high=0.30)
        desc = "Vision / space control from your smokes and stall utility."
        name = "Role anchor: Controller VCS"
    else:  # sentinel
        score = _invert_rate(stats.early_death_rate, low=0.12, high=0.30)
        desc = "Lower early-death rate is good: sentinels shine by surviving and making sites miserable to hit."
        name = "Role anchor: Sentinel early-death control"

    return score, Driver(name=name, contribution=score, description=desc)


def _compute_teamwork_vector(stats: MatchStats) -> Tuple[float, List[Driver]]:
    """
    Combine teamwork-related stats into a single normalized score.
    """
    components: List[Tuple[str, float, str]] = []

    kast_norm = _normalize_rate(stats.kast, low=0.65, high=0.78)
    components.append((
        "Teamwork: KAST",
        kast_norm,
        "Round participation (KAST). Good KAST means you're present in key fights."
    ))

    assist_norm = _normalize_rate(stats.assist_rate, low=0.12, high=0.25)
    components.append((
        "Teamwork: Assist Rate",
        assist_norm,
        "Assists per round – you consistently help teammates finish fights."
    ))

    spike_norm = _normalize_rate(stats.spike_actions_rate, low=0.08, high=0.20)
    components.append((
        "Teamwork: Spike Actions",
        spike_norm,
        "Plant/defuse involvement. Higher means you're reliably doing the boring but essential jobs."
    ))

    pp_norm = _normalize_rate(stats.post_plant_win_rate, low=0.45, high=0.62)
    components.append((
        "Teamwork: Post-plant",
        pp_norm,
        "Post-plant round win rate – how often your team converts once spike is down."
    ))

    valid_scores = [c[1] for c in components]
    if valid_scores:
        team_score = sum(valid_scores) / len(valid_scores)
    else:
        team_score = 0.0

    drivers = [Driver(name=name, contribution=score, description=desc) for name, score, desc in components]
    return team_score, drivers


def _compute_trend_and_consistency(stats: MatchStats) -> Tuple[float, float, List[Driver]]:
    """
    Use recent RR changes to estimate:
    - trend: are you gaining or losing?
    - consistency: how swingy you are.
    """
    rr_diffs = stats.recent_match_rr_diffs or []
    drivers: List[Driver] = []

    if not rr_diffs:
        return 0.0, 0.0, drivers

    n = len(rr_diffs)
    avg = sum(rr_diffs) / n
    var = sum((x - avg) ** 2 for x in rr_diffs) / max(1, n - 1)
    std = math.sqrt(var)

    trend_score = _normalize_rate(avg, low=-15.0, high=15.0)

    if std <= 0.0:
        consistency_score = 0.0
    else:
        consistency_score = _invert_rate(std, low=8.0, high=25.0)

    drivers.append(Driver(
        name="Trend: RR per match",
        contribution=trend_score,
        description=f"Your recent average RR change is {avg:+.1f} per match."
    ))
    drivers.append(Driver(
        name="Consistency: RR volatility",
        contribution=consistency_score,
        description=f"Your recent RR swings have a volatility (std dev) of {std:.1f}."
    ))

    return trend_score, consistency_score, drivers


def _compute_confidence(stats: MatchStats) -> float:
    """
    Confidence goes up with more rounds and more matches in recent history.
    Very rough heuristic; we just want a 0-1 value that feels right.
    """
    rounds = stats.rounds_played
    rr_len = len(stats.recent_match_rr_diffs or [])

    volume_factor = 1.0 - math.exp(-rounds / 40.0)
    recency_factor = 1.0 - math.exp(-rr_len / 8.0)

    confidence = 0.6 * volume_factor + 0.4 * recency_factor
    return _clamp(confidence, 0.0, 1.0)


def calculate_aim(stats: MatchStats) -> AIMResult:
    """
    Main AIM v0.2 core computation.

    Produces:
        - aim_index           [-1, 1]
        - offset_points       [0, 100]
        - confidence          [0, 1]
        - RR trajectory estimate
        - projected matches to rank-up
        - drivers & coaching notes
    """

    role_anchor_score, role_driver = _compute_role_anchor(stats)
    teamwork_score, teamwork_drivers = _compute_teamwork_vector(stats)
    trend_score, consistency_score, trend_drivers = _compute_trend_and_consistency(stats)

    rr_bias_score = _normalize_rate(stats.avg_rr_gain_loss, low=-10.0, high=10.0)
    rr_driver = Driver(
        name="RR bias",
        contribution=rr_bias_score,
        description=f"Your current average RR per match is {stats.avg_rr_gain_loss:+.1f}."
    )

    confidence = _compute_confidence(stats)

    w_role = 0.35
    w_team = 0.30
    w_trend = 0.20
    w_consistency = 0.10
    w_rr_bias = 0.05

    raw_index = (
        w_role * role_anchor_score +
        w_team * teamwork_score +
        w_trend * trend_score +
        w_consistency * consistency_score +
        w_rr_bias * rr_bias_score
    )

    aim_index = math.tanh(raw_index)
    offset_points = (aim_index + 1.0) * 50.0

    rr_trajectory_per_match = stats.avg_rr_gain_loss + aim_index * 4.0

    projected_matches_to_rank_up = None
    if rr_trajectory_per_match > 1e-6:
        rr_needed = max(0.0, 100.0 - float(stats.current_rr))
        projected_matches_to_rank_up = rr_needed / rr_trajectory_per_match

    drivers: List[Driver] = [role_driver, rr_driver]
    drivers.extend(teamwork_drivers)
    drivers.extend(trend_drivers)
    drivers.sort(key=lambda d: abs(d.contribution), reverse=True)

    temp_result = AIMResult(
        aim_index=aim_index,
        offset_points=offset_points,
        confidence=confidence,
        rr_trajectory_per_match=rr_trajectory_per_match,
        projected_matches_to_rank_up=projected_matches_to_rank_up,
        drivers=drivers,
        coaching_notes=""
    )

    coaching_notes = generate_coaching_notes(stats, temp_result)

    final_result = AIMResult(
        aim_index=aim_index,
        offset_points=offset_points,
        confidence=confidence,
        rr_trajectory_per_match=rr_trajectory_per_match,
        projected_matches_to_rank_up=projected_matches_to_rank_up,
        drivers=drivers,
        coaching_notes=coaching_notes
    )

    return final_result
