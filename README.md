# Hybrid RAG & Multi-Agent Incident Root-Cause Analyzer

A production-style SRE diagnostic assistant built with **Python, LangGraph, Qdrant, BM25, FastAPI, and Ragas**.

## Features
- **Multi-Agent LangGraph Workflow:** Parses raw microservice logs (HTTP 500s, OOMKilled, Kafka timeouts, TLS errors), retrieves matching troubleshooting runbooks, and generates cited root-cause analyses.
- **Hybrid Retrieval (RRF):** Combines **BM25** lexical search with **Qdrant** semantic vector search using Reciprocal Rank Fusion so exact error codes and semantic descriptions both rank highly.
- **FastAPI Service:** Exposes `/analyze` and `/health` endpoints with end-to-end latency tracking.
- **Automated Evaluation:** Uses **Ragas** (`faithfulness`, `context_precision`, `answer_relevancy`) over a test suite of synthetic incidents.

## Quickstart
1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```
2. **Set environment variables:**
   ```bash
   cp .env.example .env
   # Add your OPENAI_API_KEY in .env
   ```
3. **Run the FastAPI server:**
   ```bash
   uvicorn src.api:app --reload
   ```
4. **Test the `/analyze` endpoint:**
   ```bash
   curl -X POST http://127.0.0.1:8000/analyze \
     -H "Content-Type: application/json" \
     -d '{"logs": "WARN kubelet - Pod payment-worker terminated: OOMKilled exitCode=137"}'
   ```
5. **Run the Ragas evaluation suite:**
   ```bash
   python -m eval.run_eval
   ```

## Evaluation Results (Local Hybrid Retrieval Benchmark)

| Metric | Score |
|---|---|
| **Hit@1 (Top-1 Precision)** | 100.0% (4/4 incidents) |
| **Hit@3 (Recall@3)** | 100.0% (4/4 incidents) |
| **Avg End-to-End Latency** | 13.6ms |

| Incident | Expected | Top-3 Retrieved | Hit@1 | Latency |
|---|---|---|---|---|
| INC-001 (Kafka Timeout) | RB-101 | RB-101, RB-405, RB-302 | True | 23.3ms |
| INC-002 (OOMKilled) | RB-204 | RB-204, RB-302, RB-101 | True | 9.9ms |
| INC-003 (HTTP 500 DB Pool) | RB-302 | RB-302, RB-101, RB-405 | True | 10.9ms |
| INC-004 (TLS Expired) | RB-405 | RB-405, RB-302, RB-101 | True | 10.1ms |




## Demo

### 1. FastAPI Request (`POST /analyze`)
![API Request](assets/api_request.png)

### 2. Root-Cause Analysis Response (`200 OK`)
![API Response](assets/api_response.png)

### 3. Evaluation Benchmark Output
![Evaluation Results](assets/eval_results.png)
