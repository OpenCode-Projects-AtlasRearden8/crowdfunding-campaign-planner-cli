# STATUS

## What was built

A Python CLI for indie creators planning a Kickstarter or Indiegogo launch. Features:

- **Funding goal modeling** (`plan` subcommand): computes the minimum funding goal from one-time costs, platform fee rate, fixed fee per pledge, and a user-chosen safety margin. The algorithm guarantees that the net amount after fees covers costs plus margin.
- **Reward tier planning**: define tiers with name, amount per backer, and backer count; the tool projects total pledges and flags break‑even gaps (goal vs. projected).
- **Timeline generation**: given a `--launch-date YYYY-MM-DD` and milestone offsets in days, the tool outputs each milestone date. Handles month boundaries and leap years.
- **Export**: output as Markdown (`--format markdown`) or JSON (`--format json`), write to a file with `--output` or print to stdout.
- **Backer updates** (`update` subcommand): sends a short prompt to an OpenAI‑compatible endpoint (default Ollama at `http://localhost:11434/v1`) and returns the generated text. The endpoint and model are configurable via `--endpoint` and `--model`. Falls back to a clear error message if the endpoint cannot be reached.
- **Zero‑dependency code base**: uses only the Python standard library; no third‑party packages required.

Package layout:

```
campaign_planner/
  __init__.py   (version 1.0.0)
  __main__.py   (entry point for `python -m campaign_planner`)
  cli.py        (argparse with `plan` and `update` subcommands)
  core.py       (compute_funding_goal, compute_break_even, plan_timeline)
  export.py     (export_markdown, export_json)
  backer_updates.py (draft_update with urllib)
docs/
  getting-started.md    (installation, quick start, usage, config reference)
  budget-modeling.md    (goal formula, example walkthrough, break‑even gap,
                          margin rationale, exporting, real‑world connection)
  reward-timeline.md    (defining tiers, closing the gap, building the timeline,
                          best practices, backer updates)
idea.md          (post‑gate build demand check: problem, who, today, alternatives,
                  why this wins, VERDICT: BUILD)
README.md        (overview, installation, usage commands, configuration table,
                  documentation links, license and credits)
LICENSE          (MIT License, Copyright (c) 2026 Asdale Dynamics, LLC)
STATUS.md        (this file)
tests/
  test_core.py        (funding goal, break‑even, timeline tests)
  test_cli.py         (CLI markdown/JSON output, update error, missing args)
  test_backer_updates.py (mocked LLM endpoint success and error)
```

## How to run it

From the repository root (no installation required):

### Plan a campaign

```bash
python -m campaign_planner plan \
    --costs 1200,800,300 \
    --fee-rate 0.05 \
    --fixed-fee 0 \
    --margin 0.1 \
    --tiers '[{"name":"Early Bird","amount":25,"count":200},{"name":"Standard","amount":50,"count":80}]' \
    --format markdown
```

Add `--output my-plan.md` to write the Markdown summary to a file. Use `--format json` for JSON output. Omit `--tiers` if you only need the goal from costs.

### Draft a backer update

```bash
python -m campaign_planner update \
    --context "We hit 50% of our goal on day 10. Early Bird tier sold out." \
    --endpoint http://localhost:11434/v1 \
    --model llama3
```

The default endpoint is Ollama at `http://localhost:11434/v1`; override with `--endpoint` and `--model` for a remote host.

### Run the tests

```bash
python -m pytest
```

All 13 tests pass offline (no network access, no API keys).

## Verification results

- **idea.md**: present, contains Problem / Who / Today / Alternatives / Why this wins / VERDICT: BUILD
- **STATUS.md**: present
- **LICENSE**: present, copyright line exactly `Copyright (c) 2026 Asdale Dynamics, LLC`
- **README.md**: present, includes Usage section with copy‑paste commands, credits Asdale Dynamics, LLC
- **Docs**: 3 markdown files (`getting-started.md`, `budget-modeling.md`, `reward-timeline.md`) with a combined 3000 words, internal links between them, zero TODO/FIXME/stub markers
- **Tests**: 13 pytest tests all pass; suite runs without network
- **No .github/workflows files**, no secrets or API keys in any file, no stub markers in code or docs

## Known gaps

- The `plan` subcommand does not yet validate that `--fee-rate` is between 0 and 1, or that `--margin` is between 0 and 1 (out‑of‑range values may cause division‑by‑zero or unexpected rounding).
- The `update` subcommand currently only prints the LLM's raw response; there is no rich text formatting or markdown rendering of the generated update.
- The funding‑goal algorithm assumes a single fixed fee per pledge; some platforms charge a percentage‑based fee plus a transaction fee that may vary by currency or region.
- The timeline feature does not yet support calendar‑date offsets (e.g., "the first Monday after launch"); it only accepts integer day offsets from the launch date.
- No help text is shown when running `python -m campaign_planner` without a subcommand other than the built‑in argparse help; users must invoke `plan --help` or `update --help` for details.

These gaps are low‑priority for the initial release and can be addressed in future iterations.