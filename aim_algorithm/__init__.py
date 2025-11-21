"""
AIM Algorithm v0.2 core package.

Main entrypoint:

    calculate_aim(match_stats: MatchStats) -> AIMResult
"""

from .models import MatchStats, AIMResult, Driver, Role
from .calculator import calculate_aim

__all__ = ["MatchStats", "AIMResult", "Driver", "Role", "calculate_aim"]
