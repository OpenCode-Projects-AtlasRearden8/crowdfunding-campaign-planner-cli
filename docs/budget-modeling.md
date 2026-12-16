# Budget Modeling

This section explains the math behind the funding goal computation, how platform fees and fixed fees affect the amount you need to raise, and how the safety margin protects you from unexpected costs. The goal is to guarantee that, after all fees are deducted, the net amount you receive covers your total costs plus a buffer.

See also: [Getting Started](getting-started.md) · [Reward and Timeline](reward-timeline.md)

## Funding Goal Formula

The core formula ties together four numbers: the sum of your one-time costs, the platform fee rate, any fixed fee per pledge, and a margin you choose for safety.

Let

- C = sum of all your one-time costs
- r = platform fee rate as a decimal (e.g., 0.05 for 5%)
- f = fixed fee per pledge (e.g., 0.25)
- m = safety margin fraction (e.g., 0.1 for 10%)
- G = funding goal (what we solve for)

The amount you actually receive after fees is

```
G * (1 - r) - f   (per-pledge, summed over all pledges)
```

You need that net amount to be at least C * (1 + m) so that your real costs and the margin are fully covered. Solving for G gives the inequality above, which yields

```
G >= ( C * (1 + m) + f ) / (1 - r)
```

Because G must be an integer (you cannot raise a fraction of a dollar), the algorithm rounds up:

```
G = ceil( (C * (1 + m) + f) / (1 - r) - 1e-12 )
```

A small upward adjustment loop then guarantees that the net really meets the required amount even after rounding.

```python
def compute_funding_goal(costs, fee_rate, fixed_fee, margin=0.1):
    total_cost = sum(costs)
    required = total_cost * (1 + margin)
    goal = math.ceil((required + fixed_fee) / (1 - fee_rate) - 1e-12)
    while goal * (1 - fee_rate) - fixed_fee < required:
        goal += 1
    return goal
```

## Example Walkthrough

Suppose your costs are $1,200 (production) + $800 (shipping supplies) + $300 (ISBN and cataloging) = $2,300. You set a 10% margin, the platform fee is 5% (0.05), and there is no fixed fee per backer.

- C = 2,300
- m = 0.1 → required = 2,300 × 1.10 = 2,530
- r = 0.05, f = 0 → goal = ceil(2,530 / 0.95) = ceil(2,663.1579) = 2,664

After fees, the net is 2,664 × (1 − 0.05) = 2,664 × 0.95 = 2,530.80, which is just above 2,530. So a goal of 2,664 covers your costs with the 10% margin.

If you also have a fixed fee of $0.25 per backer and expect 300 backers, the extra fixed-fee burden is 0.25 × 300 = $75. The algorithm incorporates it automatically: required stays 2,530, but the formula becomes goal = ceil((2,530 + 0.25) / 0.95) ≈ ceil(2,663.513) = 2,665 depending on exact rounding. You can see the effect by running:

```bash
python -m campaign_planner plan \
    --costs 1200,800,300 \
    --fee-rate 0.05 \
    --fixed-fee 0.25 \
    --margin 0.1 \
    --tiers '[{"name":"Early","amount":25,"count":300}]' --format markdown
```

## Break-Even Gap

Once the funding goal and reward tiers are known, the tool computes the **projected total pledges**:

```
projected = sum( tier.amount * tier.count for each tier )
```

The **shortfall** (or overage) is:

```
shortfall = goal - projected
```

- If shortfall > 0: the goal exceeds what your tiers can realistically deliver. This is a break-even gap; you would need additional backers or higher tier amounts to close it.
- If shortfall < 0: projected pledges exceed the goal, giving you a cushion for unexpected expenses.
- If shortfall = 0: projected pledges exactly match the goal, which is rare in practice because real pledges will deviate due to timing and donor behavior.

The tool prints a flag line in the Markdown export:

> **Flag:** The goal exceeds projected pledges. Increase backer counts or tier amounts.

or the reverse.

## Safety Margin Rationale

The margin protects you from three common risks:

1. **Unanticipated production cost overruns** – materials may become more expensive, shipping rates shift, or you discover a hidden cost after the campaign launches.
2. **Lower-than-expected pledge rate** – some backers drop out or choose lower-priced tiers than you planned.
3. **Fee changes** – platform fee structures can change between the planning phase and launch, altering how much you keep per dollar raised.

A 10% margin is a typical starting point; you can raise it to 15% or 20% if your cost structure is volatile. The algorithm works for any margin between 0 and 1 (exclusive of 1, because division by zero would occur).

## Margin Selection Guidelines

The safety margin is your cushion against surprises. Pick it based on how much of an impact you want:

- **10% (0.1)** — typical for small indie projects with stable costs.
- **15%** — useful when shipping or fulfillment costs are unpredictable.
- **20%** — recommended if you expect donor fatigue, high production costs, or fee changes between planning and launch.

You can change `--margin` at runtime. The algorithm works for any value strictly between 0 and 1; at 1 division by zero would occur. A larger margin raises the goal but reduces risk of running out of money mid-campaign.

Example: For Maya's novel ($2,300 cost), a 5% fee, no fixed fee, and 10% margin gives goal 2664. If she adds $75 in expected backer fees, raising margin to 15% pushes the goal to about 2800. She can compare both numbers side-by-side and pick the one that feels right.

## Exporting the Model

Both the Markdown and JSON exports include the computed goal, the shortfall, and the tier breakdown. You can feed the JSON output into spreadsheets, automated dashboards, or further Python analysis. The Markdown output is ready to paste into a Notion page, a README, or a campaign update document.

## Real-World Connection

Indie authors like Maya, who wrote this project, often build budgets in scattered notes: a text file listing printing costs, another email with shipping quotes, and a half-finished spreadsheet where she adds platform fees mentally. By using `compute_funding_goal`, she gets a concrete number instead of guessing. For example, her novel's $3,200 production cost plus $500 shipping plus a 10% margin equals $3,520 needed before fees; at 5% fee, the goal comes to $3,750 — far more realistic than the $5,000 she previously guessed.

She uses this tool.