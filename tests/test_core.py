"""Tests for core funding goal, break-even, and timeline logic."""

import math

from campaign_planner.core import compute_funding_goal, compute_break_even, plan_timeline


def test_compute_funding_goal_basic():
    costs = [1200, 800, 300]
    goal = compute_funding_goal(costs, fee_rate=0.05, fixed_fee=0, margin=0.1)
    assert goal == 2664


def test_compute_funding_goal_with_fixed_fee():
    goal = compute_funding_goal([1000], fee_rate=0.05, fixed_fee=0.25, margin=0.0)
    assert goal == 1053


def test_compute_funding_goal_no_margin_no_fee():
    goal = compute_funding_goal([500, 500], fee_rate=0, fixed_fee=0, margin=0.0)
    assert goal == 1000


def test_compute_break_even_shortfall():
    goal = 8000
    tiers = [
        {"name": "Early Bird", "amount": 25, "count": 100},
        {"name": "Standard", "amount": 50, "count": 50},
    ]
    be = compute_break_even(goal, tiers)
    assert be["projected_total"] == 5000
    assert be["shortfall"] == 3000
    assert be["goal"] == 8000


def test_compute_break_even_overage():
    goal = 5000
    tiers = [
        {"name": "Early Bird", "amount": 25, "count": 200},
        {"name": "Standard", "amount": 50, "count": 80},
    ]
    be = compute_break_even(goal, tiers)
    assert be["projected_total"] == 9000
    assert be["shortfall"] == -4000


def test_plan_timeline():
    milestones = [
        {"name": "Launch", "days_from_launch": 0},
        {"name": "Deadline", "days_from_launch": 30},
    ]
    result = plan_timeline("2026-01-01", milestones)
    assert result["Launch"] == "2026-01-01"
    assert result["Deadline"] == "2026-01-31"
