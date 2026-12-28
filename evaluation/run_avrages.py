import argparse
import json
from pathlib import Path

DEFAULT_INPUT = Path(__file__).parent / "results" / "baseline_50.jsonl"
DEFAULT_OUTPUT = Path(__file__).with_name("evaluation_averages.json")

parser = argparse.ArgumentParser()
parser.add_argument("--input", type=Path, default=DEFAULT_INPUT)
parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
args = parser.parse_args()

json_path = args.input
averages_path = args.output
groundedness_scores = []
relevance_scores = []
precision_scores = []
count=0
abstained_count=0
dataset_path = Path(__file__).with_name("document_qa_golden_dataset.json")
with dataset_path.open(encoding="utf-8") as file:
    answerable_by_id = {c["id"]: c["answerable"] for c in json.load(file)["cases"]}
with json_path.open(encoding="utf-8") as file:
    for line in file:
        result = json.loads(line)
        if result.get("actual_output") is not None and  answerable_by_id.get(result["id"]) ==True:
            if result.get("groundedness_score") is not None:
                groundedness_scores.append(result["groundedness_score"])

            if result.get("relevance_score") is not None:
                relevance_scores.append(result["relevance_score"])

            if result.get("precision_score") is not None:
                precision_scores.append(result["precision_score"])
        elif answerable_by_id.get(result["id"]) is False:
             count+=1
             if "do not provide" in result.get("actual_output","").lower():
                  abstained_count+=1
    abstained_rate=abstained_count/count if count > 0 else None
    avg_groundness=sum(groundedness_scores)/len(groundedness_scores)
    avg_precision=sum(precision_scores)/len(precision_scores)
    avg_relevance=sum(relevance_scores)/len(relevance_scores)
    case_score = {
        "answerable": {
            "groundedness": {"mean": avg_groundness, "count": len(groundedness_scores)},
            "relevance": {"mean": avg_relevance, "count": len(relevance_scores)},
            "precision": {"mean": avg_precision, "count": len(precision_scores)},
        }
    ,
    "unanswerable":{
            "count": count,
            "abstained_count": abstained_count,
            "abstention_rate": abstained_rate
    }}

with averages_path.open("w", encoding="utf-8") as file:
        json.dump(case_score, file, indent=2)