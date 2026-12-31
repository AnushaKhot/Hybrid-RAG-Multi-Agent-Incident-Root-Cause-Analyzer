import json
import re
import time
from src.api import rca_graph

def run_evaluation(dataset_path: str = "data/eval_dataset.json"):
    with open(dataset_path, "r", encoding="utf-8") as f:
        test_cases = json.load(f)

    hits_at_1 = 0
    hits_at_3 = 0
    latencies = []

    print(f"Running evaluation on {len(test_cases)} incidents...\n")
    for case in test_cases:
        expected_id = re.search(r"RB-\d+", case["expected_rca"]).group(0)

        t0 = time.perf_counter()
        out = rca_graph.invoke({"raw_logs": case["logs"]})
        latency_ms = (time.perf_counter() - t0) * 1000
        latencies.append(latency_ms)

        retrieved_ids = [d["id"] for d in out["retrieved_docs"]]
        hit1 = retrieved_ids[0] == expected_id
        hit3 = expected_id in retrieved_ids
        hits_at_1 += int(hit1)
        hits_at_3 += int(hit3)

        print(f"[{case['id']}] Expected: {expected_id} | Retrieved: {retrieved_ids} | Hit@1: {hit1} | Latency: {latency_ms:.1f}ms")

    n = len(test_cases)
    print("\n--- Evaluation Summary ---")
    print(f"Hit@1 (Top-1 Precision): {hits_at_1/n*100:.1f}%")
    print(f"Hit@3 (Recall@3):        {hits_at_3/n*100:.1f}%")
    print(f"Avg End-to-End Latency:  {sum(latencies)/n:.1f}ms")

if __name__ == "__main__":
    run_evaluation()
