import re
from typing import TypedDict, List, Dict
from langgraph.graph import StateGraph, END
from src.retrieval import HybridRetriever

class IncidentState(TypedDict):
    raw_logs: str
    parsed_summary: str
    retrieved_docs: List[Dict]
    rca_report: str

def _extract_section(markdown: str, heading: str) -> str:
    pattern = rf"## {heading}\s*\n(.*?)(?=\n## |\Z)"
    match = re.search(pattern, markdown, flags=re.S)
    return match.group(1).strip() if match else "See runbook details."

def build_rca_graph(retriever: HybridRetriever):
    def log_parser_node(state: IncidentState) -> dict:
        logs = state["raw_logs"]
        failure_mode = "Unknown Error"
        if re.search(r"OOMKilled|exitCode=137|Exit Code 137", logs, re.I):
            failure_mode = "Kubernetes OOMKilled (Exit Code 137)"
        elif re.search(r"KafkaTimeoutError|CommitFailedException|rebalance", logs, re.I):
            failure_mode = "Kafka Consumer Timeout / Rebalance Storm"
        elif re.search(r"HikariPool|QueuePool|SQLTransientConnectionException|HTTP 500", logs, re.I):
            failure_mode = "HTTP 500 / DB Connection Pool Exhaustion"
        elif re.search(r"x509|SSLHandshakeException|certificate has expired", logs, re.I):
            failure_mode = "TLS Certificate Expiration"

        summary = f"Failure Mode: {failure_mode}\nKey Log Signal: {logs.strip()[:300]}"
        return {"parsed_summary": summary}

    def retrieve_node(state: IncidentState) -> dict:
        query = f"{state['parsed_summary']} {state['raw_logs']}"
        docs = retriever.search(query, top_k=3)
        return {"retrieved_docs": docs}

    def rca_writer_node(state: IncidentState) -> dict:
        top_doc = state["retrieved_docs"][0]
        root_cause = _extract_section(top_doc["text"], "Root Cause")
        remediation = _extract_section(top_doc["text"], "Immediate Remediation")
        citations = ", ".join([f"[{d['id']}]" for d in state["retrieved_docs"]])

        report = (
            f"### Probable Root Cause\n"
            f"{root_cause}\n\n"
            f"### Evidence from Logs\n"
            f"{state['parsed_summary']}\n\n"
            f"### Immediate Remediation Steps\n"
            f"{remediation}\n\n"
            f"### Citations\n"
            f"Primary match: [{top_doc['id']}] {top_doc['title']} | All retrieved: {citations}"
        )
        return {"rca_report": report}

    workflow = StateGraph(IncidentState)
    workflow.add_node("log_parser", log_parser_node)
    workflow.add_node("retriever", retrieve_node)
    workflow.add_node("rca_writer", rca_writer_node)

    workflow.set_entry_point("log_parser")
    workflow.add_edge("log_parser", "retriever")
    workflow.add_edge("retriever", "rca_writer")
    workflow.add_edge("rca_writer", END)

    return workflow.compile()
