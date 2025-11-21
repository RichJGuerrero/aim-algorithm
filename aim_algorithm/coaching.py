from __future__ import annotations

from typing import List
from .models import MatchStats, AIMResult, Driver


def _format_driver_line(driver: Driver) -> str:
    direction = "▲" if driver.contribution > 0 else "▼"
    return f"{direction} {driver.name}: {driver.description}"


def generate_coaching_notes(stats: MatchStats, result: AIMResult, max_drivers: int = 4) -> str:
    """
    Turn raw outputs into simple, human-readable coaching text.
    This is intentionally lightweight and template-based for now.
    """

    lines: List[str] = []

    # High-level headline
    if result.aim_index >= 0.4:
        lines.append("You're on an uptrend – your underlying play looks better than your current RR shows.")
    elif result.aim_index >= 0.1:
        lines.append("You're slightly ahead of the curve – small improvements could snowball into fast gains.")
    elif result.aim_index > -0.1:
        lines.append("You're in a stabilizing zone – your play roughly matches your current rank.")
    elif result.aim_index > -0.4:
        lines.append("You're in a correction zone – some habits are dragging your RR below your potential.")
    else:
        lines.append("You're in a danger zone – current habits are consistently losing you RR.")

    # Confidence
    if result.confidence >= 0.8:
        lines.append("These readings are high confidence based on solid sample size and consistent trends.")
    elif result.confidence >= 0.5:
        lines.append("These readings are medium confidence – they should be directionally correct.")
    else:
        lines.append("These readings are low confidence – play more rounds to firm up the signal.")

    # Role-specific nudge
    role = stats.role
    if role == "duelist":
        lines.append("As a Duelist, your job is to claim space and open rounds without inting away man-advantage.")
    elif role == "initiator":
        lines.append("As an Initiator, your value comes from setting teammates up and farming safe assists.")
    elif role == "controller":
        lines.append("As a Controller, your smokes and stall utility should decide which fights even happen.")
    elif role == "sentinel":
        lines.append("As a Sentinel, your impact comes from staying alive, anchoring, and denying flanks.")

    # Drivers
    if result.drivers:
        lines.append("")
        lines.append("Top drivers this window:")
        for d in result.drivers[:max_drivers]:
            lines.append("- " + _format_driver_line(d))

    # RR trajectory info
    lines.append("")
    rr_traj = result.rr_trajectory_per_match
    if rr_traj > 0:
        lines.append(
            f"Based on this window, you're projected to gain about {rr_traj:+.1f} RR per match "
            "if you keep playing at this level."
        )
    elif rr_traj < 0:
        lines.append(
            f"Right now you're bleeding about {rr_traj:+.1f} RR per match. "
            "Tightening the weaknesses above should flatten or reverse that."
        )
    else:
        lines.append("Your current RR trend looks flat. Tweaks in your decision-making could tilt that positive.")

    if result.projected_matches_to_rank_up is not None and rr_traj > 0:
        lines.append(
            f"At this pace, you'd need roughly {result.projected_matches_to_rank_up:.1f} matches "
            "to reach the next rank threshold."
        )

    return "\n".join(lines)
