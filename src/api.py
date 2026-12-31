import time
from fastapi import FastAPI
from pydantic import BaseModel
from qdrant_client import QdrantClient
from src.config import QDRANT_URL, QDRANT_COLLECTION
from src.ingestion import load_runbooks, index_runbooks
from src.retrieval import HybridRetriever
from src.graph import build_rca_graph

app = FastAPI(title="Hybrid RAG Incident Root-Cause Analyzer")

client = QdrantClient(location=QDRANT_URL) if QDRANT_URL == ":memory:" else QdrantClient(url=QDRANT_URL)
runbooks = load_runbooks("data/runbooks")
index_runbooks(runbooks, client)

retriever = HybridRetriever(client=client, documents=runbooks, collection_name=QDRANT_COLLECTION)
rca_graph = build_rca_graph(retriever)

class AnalyzeRequest(BaseModel):
    logs: str

@app.get("/health")
def health():
    return {"status": "ok", "runbooks_loaded": len(runbooks)}

@app.post("/analyze")
def analyze_incident(req: AnalyzeRequest):
    start = time.perf_counter()
    result = rca_graph.invoke({"raw_logs": req.logs})
    latency_ms = round((time.perf_counter() - start) * 1000, 2)
    return {
        "latency_ms": latency_ms,
        "parsed_summary": result["parsed_summary"],
        "citations": [d["id"] for d in result["retrieved_docs"]],
        "rca_report": result["rca_report"],
    }
