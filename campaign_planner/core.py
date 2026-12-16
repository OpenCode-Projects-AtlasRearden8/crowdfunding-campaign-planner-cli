"""Funding goal modeling, reward tiers, timeline, and break-even detection."""


import math
from datetime import datetime, timedelta


def compute_funding_goal(costs, fee_rate, fixed_fee, margin=0.1):
    """Compute the minimum funding goal that covers total costs after fees and margin.

    Args:
        costs: list of numbers (one-time costs).
        fee_rate: platform fee rate as a decimal (e.g. 0.05 for 5%).
        fixed_fee: fixed fee per pledge (e.g. 0.25).
        margin: safety margin fraction (default 0.1 = 10%).

    Returns:
        int: minimum funding goal rounded up.
    """
    total_cost = sum(costs)
    required = total_cost * (1 + margin)
    goal = math.ceil((required + fixed_fee) / (1 - fee_rate) - 1e-12)
    while goal * (1 - fee_rate) - fixed_fee < required:
        goal += 1
    return goal


def compute_break_even(goal, tiers):
    """Compute break-even information for a funding goal and reward tiers.

    Args:
        goal: funding goal (int).
        tiers: list of dicts {name, amount, count}.

    Returns:
        dict with keys: goal, projected_total, shortfall, per_tier.
    """
    projected_total = sum(t["amount"] * t["count"] for t in tiers)
    shortfall = goal - projected_total
    per_tier = [
        {
            "name": t["name"],
            "potential": t["amount"] * t["count"],
            "count": t["count"],
            "amount": t["amount"],
        }
        for t in tiers
    ]
    return {
        "goal": goal,
        "projected_total": projected_total,
        "shortfall": shortfall,
        "per_tier": per_tier,
    }


def plan_timeline(launch_date, milestones):
    """Given a launch date and milestones (name, days_from_launch), return dates.

    Args:
        launch_date: str YYYY-MM-DD.
        milestones: list of dict {name, days_from_launch}.

    Returns:
        dict {name: date_str YYYY-MM-DD}.
    """
    ld = datetime.strptime(launch_date, "%Y-%m-%d")
    result = {}
    for m in milestones:
        d = ld + timedelta(days=m["days_from_launch"])
        result[m["name"]] = d.strftime("%Y-%m-%d")
    return result