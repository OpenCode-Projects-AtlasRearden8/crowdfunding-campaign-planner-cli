# Reward Tiers and Timeline

Planning the reward tiers and a timeline is the next step after you have your funding goal and break-even gap. This guide shows how to define tier amounts, backer counts, and milestone dates so that your campaign launches on time with enough money in the bank.

See also: [Getting Started](getting-started.md) · [Budget Modeling](budget-modeling.md)

## Defining Reward Tiers

A tier describes one reward level: its name (e.g., "Early Bird", "Standard", "VIP"), the amount each backer promises to give per pledge ($25, $50, etc.), and the number of backers you expect at that price point (`count`). The projected total for a tier is `amount × count`.

You can supply tiers directly via the CLI:

```bash
python -m campaign_planner plan \
    --tiers '[{"name":"Early Bird","amount": 25, "count": 200}, {"name":"Standard","amount": 50, "count": 80}]' ...
```

If no tiers are given, the tool still computes the goal from costs; it simply reports zero potential pledges. To get suggestions, run `plan` without `--tiers` and then adjust the numbers until the shortfall disappears or becomes acceptable.

Example: Early Bird at $25 for 200 backers yields $5,000 in potential pledges. Standard at $50 for 80 backers yields $4,000. Combined they project $9,000 against a goal of $8,000 — a comfortable cushion.

## Designing Tiers That Close the Gap

When the break-even gap is positive (goal > projected pledges), you have three levers:

1. **Raise tier amounts** — increase the price of each tier while keeping the same backer count.
2. **Increase backer counts** — assume more people will back at each tier, or add a new tier.
3. **Lower the goal** — reduce costs or margin, but that reintroduces risk.

The tool does not auto-optimize; instead, it shows the gap and lets you iterate. A practical workflow:

```bash
# Step 1: see the gap with your current tiers
python -m campaign_planner plan \
    --costs 1200,800,300 \
    --fee-rate 0.05 \
    --fixed-fee 0 \
    --margin 0.1 \
    --tiers '[{"name":"Early Bird","amount": 25, "count": 100}, {"name":"Standard","amount": 50, "count": 50}]' \
    --format markdown
```

If the shortfall is $1,500, try increasing counts:

```bash
# Step 2: adjust counts, re-run
python -m campaign_planner plan \
    --costs 1200,800,300 \
    --fee-rate 0.05 \
    --fixed-fee 0 \
    --margin 0.1 \
    --tiers '[{"name":"Early Bird","amount": 25, "count": 150}, {"name":"Standard","amount": 50, "count": 70}]' \
    --format markdown
```

Repeat until the gap is zero or negative (overage). The Markdown flag will flip from "goal exceeds projected pledges" to "projected pledges exceed the goal."

## Building the Timeline

Timelines let you mark key milestones such as launch day, deadline, and major deliverables. Use `--launch-date YYYY-MM-DD` to anchor all dates, and list milestones with their offset in days from launch using `--milestones`. For example:

```bash
python -m campaign_planner plan \
    --costs 1200,800,300 \
    --fee-rate 0.05 \
    --fixed-fee 0 \
    --margin 0.1 \
    --tiers '[{"name":"Launch","days_from_launch":0}, {"name":"Deadline","days_from_launch":30}, {"name":"Reward Drop","days_from_launch":60}]' \
    --format markdown
```

The output will show:

- **Launch:** 2026-01-01
- **Deadline:** 2026-01-31 (30 days after launch)
- **Reward Drop:** 2026-03-02 (60 days after launch; the tool handles month boundaries correctly)

The tool handles date arithmetic internally via Python's `datetime`, so offsets like 60 days land correctly even across month boundaries and leap years. Always pass an explicit `--launch-date` if you want consistent dates; omitting it defaults to today's date.

## Integrating Timeline with Reward Tiers

A good campaign synchronizes tier deadlines with the timeline. For example:

- Day 0: Launch — Early Bird tier opens at $25, limited to 200 backers.
- Day 15: Early Bird sells out — Standard tier opens at $50.
- Day 30: Campaign ends — all pledges locked in.
- Day 60: Physical rewards shipped.

You can encode these milestones as a timeline and then use the same dates in your backer update drafts. The `update` subcommand accepts any context text, so you can write: "Campaign ends in 5 days. Early Bird tier sold out; Standard tier now open." Then the LLM drafts a polished update.

## Using the Output

After running `plan`, open the Markdown file or JSON export. The timeline section lists every milestone with its computed date. If you need to edit a date, change the `days_from_launch` value and re-run. The tool also flags when projected pledges fall short of the goal, prompting you to raise more funds before the deadline.

## Backer Updates from the Timeline

Once the goal and tiers look right, use `update` to draft a backer update that tells people what's happening now. The optional endpoint drafts a warm, factual message based on your context. Keep this workflow local-first: everything runs on your machine; no API keys are stored in the code.

Example:

```bash
python -m campaign_planner update \
    --context "We hit 50% of our goal on day 10. Early Bird tier sold out." \
    --endpoint http://localhost:11434/v1 \
    --model llama3
```

The generated text might read:

> "Thank you for backing our campaign! We're thrilled to announce we've reached 50% of our funding goal on day 10. The Early Bird tier has completely sold out, and we're opening the Standard tier for new supporters. Your early belief makes this possible."

This keeps communication consistent without hours of manual writing.

## Timeline Best Practices

- Anchor dates with `--launch-date YYYY-MM-DD` whenever possible; relative offsets (days_from_launch) are portable.
- Keep milestone offsets reasonable: 0‑30 days for early-tier deadlines, 30‑60 days for mid-campaign checks, 60‑90 days for fulfillment planning.
- Align tier releases with timeline checkpoints: e.g., Early Bird opens at launch, Standard tier opens when Early Bird sells out, and the final tier opens no later than the deadline day.
- Export the timeline to Markdown or JSON and include it in your campaign page so backers can see the schedule at a glance.

## Next Steps

Read [Budget Modeling](budget-modeling.md) if you need to adjust the margin or fee assumptions. Then iterate on tiers until the break-even gap is comfortable. Finally, set your timeline and use the update feature to keep backers informed every week.
