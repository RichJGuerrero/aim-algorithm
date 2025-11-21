import json
from pathlib import Path

from aim_algorithm import MatchStats, calculate_aim


def main() -> None:
    demo_path = Path(__file__).with_name("demo_input.json")
    data = json.loads(demo_path.read_text(encoding="utf-8"))

    stats = MatchStats(**data)
    result = calculate_aim(stats)

    print("=== AIM v0.2 Demo ===")
    print(f"Role: {stats.role} | Agent: {stats.agent_name} | Rank: {stats.rank_tier}")
    print(f"AIM Index:      {result.aim_index:+.3f}")
    print(f"Offset Points:  {result.offset_points:.1f} / 100")
    print(f"Confidence:     {result.confidence:.2f}")
    print(f"RR Trajectory:  {result.rr_trajectory_per_match:+.1f} RR / match")
    if result.projected_matches_to_rank_up is not None:
        print(f"Matches to rank up (est.): {result.projected_matches_to_rank_up:.1f}")
    else:
        print("Matches to rank up (est.): N/A (non-positive trajectory)")

    print("\n--- Top Drivers ---")
    for d in result.drivers[:5]:
        print(f"* {d.name}: {d.contribution:+.3f}")

    print("\n--- Coaching Notes ---")
    print(result.coaching_notes)


if __name__ == "__main__":
    main()
