from aim_algorithm import MatchStats, calculate_aim


def test_calculate_aim_basic():
    stats = MatchStats(
        role="duelist",
        rounds_played=20,
        current_rr=50,
        avg_rr_gain_loss=3.0,
        recent_match_rr_diffs=[10, 5, 15],
        first_blood_participation=0.25,
        assists_per_round=None,
        vision_control_score=None,
        early_death_rate=0.20,
        kast=0.72,
        spike_actions_rate=0.12,
        post_plant_win_rate=0.55,
        assist_rate=0.18,
        rank_tier="Diamond 1",
        agent_name="Reyna",
    )

    result = calculate_aim(stats)
    assert -1.0 <= result.aim_index <= 1.0
    assert 0.0 <= result.offset_points <= 100.0
    assert 0.0 <= result.confidence <= 1.0
    assert result.drivers  # non-empty
