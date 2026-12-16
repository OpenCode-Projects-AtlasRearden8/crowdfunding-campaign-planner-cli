"""Command-line interface for the crowdfunding campaign planner."""

import argparse
import json
import sys

from .core import compute_funding_goal, compute_break_even
from .export import export_markdown, export_json
from .backer_updates import draft_update


def cmd_plan(args):
    """Execute the plan subcommand."""
    costs = [float(c) for c in args.costs.split(",") if c.strip()]
    fee_rate = float(args.fee_rate)
    fixed_fee = float(args.fixed_fee)
    margin = float(args.margin)
    tiers = json.loads(args.tiers) if args.tiers else []
    goal = compute_funding_goal(costs, fee_rate, fixed_fee, margin)
    break_even = compute_break_even(goal, tiers)
    output_format = args.format.lower()

    if output_format == "markdown":
        text = export_markdown(goal, tiers, break_even)
    elif output_format == "json":
        text = json.dumps(export_json(goal, tiers, break_even), indent=2)
    else:
        print(f"Unknown format: {args.format}", file=sys.stderr)
        sys.exit(1)

    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(text)
    else:
        print(text)


def cmd_update(args):
    """Execute the update subcommand."""
    endpoint = args.endpoint if args.endpoint else "http://localhost:11434/v1"
    model = args.model if args.model else "llama3"
    result = draft_update(endpoint, model, args.context)
    print(result)


def build_parser():
    """Build the top-level argument parser."""
    parser = argparse.ArgumentParser(
        prog="campaign_planner",
        description="Plan a Kickstarter or Indiegogo campaign: funding goal, reward tiers, timeline, break-even gap.",
    )
    sub = parser.add_subparsers(dest="command")

    p = sub.add_parser("plan", help="Plan a crowdfunding campaign")
    p.add_argument("--costs", required=True, help="Comma-separated costs, e.g. 1200,800,300")
    p.add_argument("--fee-rate", required=True, help="Platform fee rate as decimal, e.g. 0.05")
    p.add_argument("--fixed-fee", default="0", help="Fixed fee per pledge, e.g. 0.25")
    p.add_argument("--margin", default="0.1", help="Safety margin fraction, e.g. 0.1")
    p.add_argument("--tiers", default="None", help="JSON list of tier dicts, e.g. '[{\"name\":\"Early Bird\",\"amount\":25,\"count\":50}]'")
    p.add_argument("--format", choices=["markdown", "json"], default="markdown", help="Output format")
    p.add_argument("--output", default="", help="Output file path; prints to stdout if omitted")
    p.set_defaults(func=cmd_plan)

    u = sub.add_parser("update", help="Draft a backer update via LLM")
    u.add_argument("--context", required=True, help="Short context/prompt for the update")
    u.add_argument("--endpoint", default="", help="OpenAI-compatible endpoint URL (default Ollama)")
    u.add_argument("--model", default="", help="Model name (default llama3)")
    u.set_defaults(func=cmd_update)

    return parser


def main(argv=None):
    """Entry point for the CLI."""
    parser = build_parser()
    args = parser.parse_args(argv)
    if not args.command:
        parser.print_help()
        sys.exit(1)
    args.func(args)


if __name__ == "__main__":
    main()
