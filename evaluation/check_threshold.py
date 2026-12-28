import argparse
import json
import sys
from pathlib import Path

DEFAULT_AVERAGES = Path(__file__).with_name("evaluation_averages.json")

parser = argparse.ArgumentParser()
parser.add_argument("--averages", type=Path, default=DEFAULT_AVERAGES)
parser.add_argument("--min-groundedness", type=float, default=0.85)
parser.add_argument("--min-relevance", type=float, default=0.90)
parser.add_argument("--min-precision", type=float, default=0.65)
parser.add_argument("--min-abstention", type=float, default=0.85)
args = parser.parse_args()

with args.averages.open(encoding="utf-8") as file:
    averages = json.load(file)

groundedness = averages["answerable"]["groundedness"]["mean"]
relevance = averages["answerable"]["relevance"]["mean"]
precision = averages["answerable"]["precision"]["mean"]
abstention = averages["unanswerable"]["abstention_rate"]

failed = False

if groundedness >= args.min_groundedness:
    print(f"[PASS] groundedness: {groundedness:.3f} >= {args.min_groundedness}")
else:
    print(f"[FAIL] groundedness: {groundedness:.3f} < {args.min_groundedness}")
    failed = True

if relevance >= args.min_relevance:
    print(f"[PASS] relevance: {relevance:.3f} >= {args.min_relevance}")
else:
    print(f"[FAIL] relevance: {relevance:.3f} < {args.min_relevance}")
    failed = True

if precision >= args.min_precision:
    print(f"[PASS] precision: {precision:.3f} >= {args.min_precision}")
else:
    print(f"[FAIL] precision: {precision:.3f} < {args.min_precision}")
    failed = True

if abstention >= args.min_abstention:
    print(f"[PASS] abstention: {abstention:.3f} >= {args.min_abstention}")
else:
    print(f"[FAIL] abstention: {abstention:.3f} < {args.min_abstention}")
    failed = True

if failed:
    sys.exit(1)
sys.exit(0)