# Crowdfunding Campaign Planner

A Python CLI for indie creators who are planning a Kickstarter or Indiegogo launch and currently build budgets in scattered notes. It models the funding goal from real costs and platform fees, plans reward tiers and a timeline, flags break-even gaps, and exports the plan as Markdown or JSON. An optional OpenAI-compatible endpoint (default Ollama) can draft backer updates.

Built by Asdale Dynamics, LLC. Licensed under the MIT License; see [LICENSE](LICENSE).

## Features

- Compute the minimum funding goal from costs, fee rate, fixed fee, and a safety margin.
- Define reward tiers (name, amount per backer, backer count) and see the projected total.
- Flag break-even gaps: the difference between the funding goal and the projected pledges.
- Export the plan as Markdown or JSON.
- Optional endpoint (default Ollama) to draft backer updates from a short prompt.

## Installation

Run from the repository root with Python 3.9 or later. No third-party packages are required.

## Usage

Copy-paste commands (run from the repository root):

Plan a campaign from costs and fees:

```
python -m campaign_planner plan --costs 1200,800,300 --fee-rate 0.05 --fixed-fee 0 --margin 0.1 --tiers '[{"name": "Early Bird", "amount": 25, "count": 200}, {"name": "Standard", "amount": 50, "count": 80}]' --format markdown
```

Draft a backer update (endpoint defaults to Ollama; override with --endpoint and --model):

```
python -m campaign_planner update --context "We are 10 days from our deadline." --endpoint http://localhost:11434/v1 --model llama3
```

## Configuration

- `--costs`: comma-separated one-time costs.
- `--fee-rate`: platform fee rate as a decimal (e.g. 0.05 for 5%).
- `--fixed-fee`: fixed fee per pledge (default 0).
- `--margin`: safety margin fraction (default 0.1).
- `--tiers`: JSON list of tier dicts with keys `name`, `amount`, `count`.
- `--format`: markdown or json.
- `--output`: write output to a file instead of stdout.
- For updates: `--endpoint` (default `http://localhost:11434/v1`) and `--model` (default `llama3`).

## Documentation

- [Getting Started](docs/getting-started.md)
- [Budget Modeling](docs/budget-modeling.md)
- [Reward and Timeline](docs/reward-timeline.md)

Run the tests with:

```
python -m pytest
```
