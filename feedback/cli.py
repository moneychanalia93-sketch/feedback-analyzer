"""The command line: python -m feedback seed | analyze | evaluate."""

import argparse
import os
import sys

from feedback import seed
from feedback.analyze import analyze
from feedback.evaluate import evaluate, format_evaluation, load_labelled
from feedback.loader import load_comments
from feedback.report import build_text, csv_rows, write_csv
from feedback.themes import load_themes

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")


# seed: write fake comments to a CSV file.
def run_seed(args):
    if args.count < 1:
        raise ValueError("--count must be at least 1")
    phrases = seed.load_phrases(os.path.join(DATA_DIR, "seed_phrases.json"))
    seed.write_sample(args.out, seed.make_rows(args.count, phrases, args.seed))
    print(f"Wrote {args.count} fake comments to {args.out} (seed {args.seed})")
    return 0


# analyze: load the file, run the pipeline, print the report, save report.csv.
def run_analyze(args):
    rows, bad_rows = load_comments(args.file)
    if not rows:
        raise ValueError(f"no valid comments found ({len(bad_rows)} rows skipped)")
    results = analyze(rows, load_themes(args.themes), args.top)
    print(build_text(results, bad_rows))
    write_csv(args.report, csv_rows(results, bad_rows))
    print(f"\nSaved {args.report}")
    return 0


# evaluate: compare the rules with the hand-labelled comments.
def run_evaluate(args):
    result = evaluate(load_labelled(args.labelled), load_themes(args.themes))
    print(format_evaluation(result))
    return 0


# Describe the three commands and their options.
def build_parser():
    default_themes = os.path.join(DATA_DIR, "themes.json")
    parser = argparse.ArgumentParser(prog="feedback", description="Find themes and feelings in customer comments")
    commands = parser.add_subparsers(dest="command", required=True)

    seed_cmd = commands.add_parser("seed", help="write fake comments to a CSV file")
    seed_cmd.add_argument("--count", type=int, default=500)
    seed_cmd.add_argument("--out", default="sample_comments.csv")
    seed_cmd.add_argument("--seed", type=int, default=42)
    seed_cmd.set_defaults(run=run_seed)

    analyze_cmd = commands.add_parser("analyze", help="print the report for a CSV file")
    analyze_cmd.add_argument("file")
    analyze_cmd.add_argument("--themes", default=default_themes)
    analyze_cmd.add_argument("--report", default="report.csv")
    analyze_cmd.add_argument("--top", type=int, default=10)
    analyze_cmd.set_defaults(run=run_analyze)

    evaluate_cmd = commands.add_parser("evaluate", help="measure accuracy on hand-labelled comments")
    evaluate_cmd.add_argument("--labelled", default=os.path.join(DATA_DIR, "labelled.csv"))
    evaluate_cmd.add_argument("--themes", default=default_themes)
    evaluate_cmd.set_defaults(run=run_evaluate)
    return parser


# Run one command. A problem with a file prints one clear line and returns 1, with no traceback.
def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        return args.run(args)
    except (OSError, ValueError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
