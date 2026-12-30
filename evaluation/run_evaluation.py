from dotenv import load_dotenv
load_dotenv()
from deepeval.models import AnthropicModel
from services.ai_service import get_assistance_gemini
import os
from database import asyncsessionlocal
import json
from pathlib import Path
from deepeval.metrics import FaithfulnessMetric,AnswerRelevancyMetric,ContextualPrecisionMetric
from deepeval.test_case import LLMTestCase
from services.retrievals import bm25
import argparse
import asyncio
judge = AnthropicModel(
    model="claude-haiku-5-5",
    api_key=os.getenv("CLAUDE_API_KEY")
)

DEFAULT_INPUT = Path(__file__).with_name("document_qa_golden_dataset.json")
DEFAULT_OUTPUT = Path(__file__).with_name("test_run.jsonl")
parser = argparse.ArgumentParser()
parser.add_argument("--input", type=Path, default=DEFAULT_INPUT)
parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
parser.add_argument("--limit",type=int,default=None)
parser.add_argument("--id",type=str,default=None)
parser.add_argument("--start",type=int,default=0)
args = parser.parse_args()
dataset_path=args.input
output_path=args.output
with dataset_path.open('r',encoding="utf-8") as file:
    dataset = json.load(file)

cases = dataset["cases"]
if args.id:
     target_id=args.id.split(",")
     cases=[c for c in cases if c["id"] in target_id]
elif args.limit:
    cases = cases[args.start:args.limit]
elif args.start:
     cases=cases[args.start:]
case_score=[]

async def main():
        async with asyncsessionlocal() as session:
                bm25.chunks_id, bm25.bm25_index = await bm25.build_bm_25_index(session)
        for case in cases:
                    async with asyncsessionlocal() as session:
                        retrieved_chunks=[]
                        def capture_chunks(chunks:list[str]):
                            retrieved_chunks.extend(chunks)

                        stream=get_assistance_gemini(session=session,user_query=case["question"],on_retrieval=capture_chunks)
                        answer_parts=[]
                        async for text in stream:
                            answer_parts.append(text)
                        answer= "".join(answer_parts)
                        stream_text_error= "there was an error during the stream"
                        if answer is None or not answer.strip() or stream_text_error in answer:
                            case_score={
                                "id": case["id"],
                                "error": "The app stream returned no answer",
                            }
                            with output_path.open("a", encoding="utf-8") as file:
                                file.write(json.dumps(case_score, ensure_ascii=False) + "\n")
                                continue
                        print("case:", case["id"])

                        print("chunks:", len(retrieved_chunks))
                        test=LLMTestCase(input=case["question"],actual_output=answer,retrieval_context=retrieved_chunks,expected_output=case["reference_answer"])
                        groundness_metric=FaithfulnessMetric(model=judge)
                        relevance_metric=AnswerRelevancyMetric(model=judge)
                        precesion_metric=ContextualPrecisionMetric(model=judge)

                        precesion_score=None
                        if case["reference_answer"] is not None:        
                            await precesion_metric.a_measure(test)
                            precesion_score=precesion_metric.score
                            await asyncio.sleep(2)

                        await groundness_metric.a_measure(test)
                        await asyncio.sleep(2)
                        await relevance_metric.a_measure(test)
                        await asyncio.sleep(2)

                        groundness_score=groundness_metric.score
                        relevance_score=relevance_metric.score
                        

                        case_score={
                            "id": case["id"],
                            "question": case["question"],
                            "expected_output": case["reference_answer"],
                            "actual_output": answer,
                            "groundedness_score": groundness_score,
                            "relevance_score": relevance_score,
                            "precision_score": precesion_score,
                            "retrieved_chunks": retrieved_chunks,
                            "groundedness_reason": groundness_metric.reason,
                            "relevance_reason": relevance_metric.reason,
                            "precision_reason": precesion_metric.reason if precesion_score is not None else None,
                        }
                        with output_path.open("a", encoding="utf-8") as file:
                            file.write(json.dumps(case_score, ensure_ascii=False) + "\n")
                    

asyncio.run(main())
