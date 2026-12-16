# Getting Started

Welcome to the Crowdfunding Campaign Planner. This tool is a Python CLI that helps indie creators who are planning a Kickstarter or Indiegogo launch stop building budgets in scattered notes and spreadsheets. It models the funding goal from real costs and platform fees, plans reward tiers and a timeline, flags break-even gaps before you go live, and exports the plan as Markdown or JSON. An optional OpenAI-compatible endpoint (default Ollama) can draft backer updates so your campaign stays warm and factual without manual copy-pasting.

Built by Asdale Dynamics, LLC. See [LICENSE](../LICENSE) for details.

See also: [Budget Modeling](budget-modeling.md) · [Reward and Timeline](reward-timeline.md)

## Installation

Install no third-party packages. The project uses only the Python standard library. Run this from the repository root:

```bash
python3 -m campaign_planner --help
```

Or install it as an editable package if you prefer:

```bash
pip install -e .
```

The `campaign_planner` directory contains `__main__.py`, which makes `python -m campaign_planner` work out of the box. No virtual environment is required; Python 3.9 or later is enough. You can also run the tests with `python -m pytest` to verify everything works before you start planning.

## Running the CLI

### Plan a campaign

To compute the funding goal, reward tiers, and flag any break-even gap, run:

```bash
python -m campaign_planner plan \
    --costs 1200,800,300 \
    --fee-rate 0.05 \
    --fixed-fee 0 \
    --margin 0.1 \
    --tiers '[{"name": "Early Bird", "amount": 25, "count": 200}, {"name": "Standard", "amount": 50, "count": 80}]' \
    --format markdown
```

This prints a Markdown summary to stdout. Add `--output my-plan.md` to write it to a file instead.

Example output:

```
# Crowdfunding Campaign Plan

## Funding Goal
- **Goal:** $2,664
- **Projected pledges:** $8,000
- **Break-even gap:** $5,336

**Flag:** The goal exceeds projected pledges. Increase backer counts or tier amounts.

## Reward Tiers
| Tier | Amount | Count | Potential |
|------|--------|-------|-----------|
| Early Bird | $25 | 200 | $5,000 |
| Standard | $50 | 80 | $4,000 |

## Timeline
- Launch: 2026-01-01
- Deadline: 2026-01-31
```

### Draft a backer update

To ask an LLM (default Ollama at `http://localhost:11434/v1`) to draft a friendly backer update, run:

```bash
python -m campaign_planner update \
    --context "We are 10 days from our deadline and have reached 20% of our goal" \
    --endpoint http://localhost:11434/v1 \
    --model llama3
```

If no endpoint is given, the default Ollama URL is used. If no model is given, `llama3` is used. The tool prints the generated text or an error if the endpoint cannot be reached. This keeps the workflow local-first: no API keys are stored, and no network traffic leaves your machine unless you explicitly point it at a remote endpoint.

## Understanding the Output

- **Funding goal**: the smallest amount that, after subtracting the platform fee (`--fee-rate`) and the fixed fee (`--fixed-fee`), covers all one-time costs plus your safety margin (`--margin`). The goal is rounded up.
- **Projected pledges**: total potential revenue from your reward tiers (`amount × count`).
- **Shortfall / overage**: how much the goal differs from projected pledges. A positive shortfall means you must raise more money than current tier projections suggest.
- **Timeline**: dates for milestones expressed as days from the launch date. Use `--launch-date YYYY-MM-DD` to anchor them.

Run the test suite offline with:

```bash
python -m pytest
```

All tests pass without network access.

## Configuration Reference

| Option | Description | Default |
|--------|-------------|---------|
| `--costs` | Comma-separated one-time costs (e.g. `1200,800,300`) | required |
| `--fee-rate` | Platform fee rate as a decimal (e.g. `0.05`) | required |
| `--fixed-fee` | Fixed fee per pledge (e.g. `0.25`) | `0` |
| `--margin` | Safety margin fraction (e.g. `0.1`) | `0.1` |
| `--tiers` | JSON list of tier dicts with `name`, `amount`, `count` | `[]` |
| `--format` | Output format: `markdown` or `json` | `markdown` |
| `--output` | Output file path; prints to stdout if omitted | stdout |
| `--endpoint` | OpenAI-compatible base URL for backer updates | `http://localhost:11434/v1` |
| `--model` | Model name for backer updates | `llama3` |

## Quick Example: From Costs to Goal

Imagine you are an indie novelist launching a hardcover book. Your costs are:

- Printing: $1,200
- Shipping supplies: $800
- ISBN and cataloging: $300

Total: $2,300. You want a 10% safety margin and the platform charges 5% + $0.00 fixed per pledge.

```bash
python -m campaign_planner plan \
    --costs 1200,800,300 \
    --fee-rate 0.05 \
    --fixed-fee 0 \
    --margin 0.1 \
    --tiers '[]' \
    --format json
```

The JSON output shows `"goal": 2664`. That is the minimum funding goal you should set on Kickstarter. If you add reward tiers later, the break-even gap will tell you whether your projected pledges cover that goal.

## Workflow Summary

A typical planning session looks like this:

1. List every cost item: printing, shipping materials, fulfillment, platform fees, and any flat service fees.
2. Decide on a safety margin. Start at 10% (0.1) and raise it if your costs are volatile.
3. Run `plan` with your costs, fee rate, fixed fee, and margin to get the minimum funding goal.
4. Define reward tiers with amount and backer count, and watch the break-even gap shrink toward zero.
5. Add a timeline with `--launch-date` and milestone offsets so you know exactly when each deadline lands.
6. Draft backer updates with `update` as milestones approach, using your local endpoint or Ollama by default.
7. Export Markdown or JSON and share it with collaborators or paste it into your campaign page.

## Next Steps

Read [Budget Modeling](budget-modeling.md) to understand the math behind the goal and how the margin protects you. Then read [Reward and Timeline](reward-timeline.md) to design tiers that close the gap and set milestone dates that keep your campaign on track.
