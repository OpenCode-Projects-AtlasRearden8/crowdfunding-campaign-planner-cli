"""Tests for CLI plan and update behavior (offline)."""

import json

import pytest

from campaign_planner.cli import main


def test_plan_markdown_output(capsys):
    argv = [
        "plan",
        "--costs", "1200,800,300",
        "--fee-rate", "0.05",
        "--fixed-fee", "0",
        "--margin", "0.1",
        "--tiers", '[{"name": "Early Bird", "amount": 25, "count": 200}, {"name": "Standard", "amount": 50, "count": 80}]',
        "--format", "markdown",
    ]
    main(argv)
    out = capsys.readouterr().out
    assert "Crowdfunding Campaign Plan" in out
    assert "**Goal:** $2,664" in out
    assert "Break-even gap" in out


def test_plan_json_output(capsys):
    argv = [
        "plan",
        "--costs", "1000",
        "--fee-rate", "0.05",
        "--fixed-fee", "0.25",
        "--margin", "0",
        "--tiers", "[]",
        "--format", "json",
    ]
    main(argv)
    out = capsys.readouterr().out
    data = json.loads(out)
    assert data["goal"] == 1053
    assert data["break_even"]["projected_total"] == 0
    assert data["break_even"]["shortfall"] == 1053


def test_plan_output_file(tmp_path):
    out_path = tmp_path / "plan.md"
    argv = [
        "plan",
        "--costs", "1000",
        "--fee-rate", "0.05",
        "--fixed-fee", "0",
        "--margin", "0",
        "--tiers", "[]",
        "--format", "markdown",
        "--output", str(out_path),
    ]
    main(argv)
    text = out_path.read_text()
    assert "Crowdfunding Campaign Plan" in text


def test_update_without_endpoint_reports_error(capsys):
    argv = [
        "update",
        "--context", "We are 10 days from our deadline.",
        "--endpoint", "http://localhost:1/v1",
        "--model", "llama3",
    ]
    main(argv)
    out = capsys.readouterr().out
    assert "Error contacting LLM endpoint" in out


def test_update_missing_required_argument_exits():
    with pytest.raises(SystemExit):
        main(["update"])
