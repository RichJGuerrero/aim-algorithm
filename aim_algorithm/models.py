from __future__ import annotations

from dataclasses import dataclass, asdict
from typing import Literal, List, Optional, Dict, Any


Role = Literal["duelist", "initiator", "controller", "sentinel"]


@dataclass
class MatchStats:
    """
    Minimal input for one match or a short recent window of matches.

    All "rate" fields are decimals (0.25 == 25%).
    Most can be left as None if unknown; they will just have neutral impact.
    """

    role: Role

    # Volume & RR context
    rounds_played: int                 # e.g. 24
    current_rr: int                    # 0–100+ (we cap logically when needed)
    avg_rr_gain_loss: float            # avg net RR per match (can be negative)

    # Recent RR history for trend / consistency (optional)
    recent_match_rr_diffs: Optional[List[float]] = None  # e.g. [+18, -3, +20]

    # Role anchor metrics
    first_blood_participation: Optional[float] = None    # duelists (0–1)
    assists_per_round: Optional[float] = None            # initiators (0–1+)
    vision_control_score: Optional[float] = None         # controllers (0–1+)
    early_death_rate: Optional[float] = None             # sentinels (0–1)

    # Teamwork vector
    kast: Optional[float] = None                         # 0–1
    spike_actions_rate: Optional[float] = None           # 0–1
    post_plant_win_rate: Optional[float] = None          # 0–1
    assist_rate: Optional[float] = None                  # 0–1 (extra assists signal)

    # Optional metadata (rank, agent, etc.) for narrative only
    rank_tier: Optional[str] = None
    agent_name: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class Driver:
    """
    Explanation piece: which factor contributed what to the AIM Index.
    """

    name: str              # e.g. "Role anchor: Duelist FBP"
    contribution: float    # signed, in the same space as aim_index components
    description: str       # short human-readable explanation


@dataclass
class AIMResult:
    """
    Primary output of the AIM Algorithm v0.2 core.
    """

    aim_index: float                # -1 .. 1
    offset_points: float            # 0 .. 100
    confidence: float               # 0 .. 1

    rr_trajectory_per_match: float  # estimated future RR per match
    projected_matches_to_rank_up: Optional[float]

    drivers: List[Driver]
    coaching_notes: str

    def to_dict(self) -> Dict[str, Any]:
        data = asdict(self)
        return data
