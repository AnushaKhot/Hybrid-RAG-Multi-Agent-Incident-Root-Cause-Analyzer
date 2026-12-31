import re
from typing import List, Dict
from rank_bm25 import BM25Okapi
from qdrant_client import QdrantClient
from src.config import QDRANT_COLLECTION
from src.ingestion import local_embed

class HybridRetriever:
    def __init__(self, client: QdrantClient, documents: List[Dict], collection_name: str = QDRANT_COLLECTION):
        self.client = client
        self.collection_name = collection_name
        self.documents = documents

        tokenized_corpus = [re.findall(r"[a-z0-9_.-]+", doc["text"].lower()) for doc in documents]
        self.bm25 = BM25Okapi(tokenized_corpus)
        self.doc_map = {doc["id"]: doc for doc in documents}

    def _rrf(self, ranked_lists: List[List[str]], k: int = 60) -> List[str]:
        scores: Dict[str, float] = {}
        for r_list in ranked_lists:
            for rank, doc_id in enumerate(r_list):
                scores[doc_id] = scores.get(doc_id, 0.0) + 1.0 / (k + rank + 1)
        return [doc_id for doc_id, _ in sorted(scores.items(), key=lambda x: x[1], reverse=True)]

    def search(self, query: str, top_k: int = 3) -> List[Dict]:
        tokenized_query = re.findall(r"[a-z0-9_.-]+", query.lower())
        bm25_scores = self.bm25.get_scores(tokenized_query)
        bm25_top_idx = sorted(range(len(bm25_scores)), key=lambda i: bm25_scores[i], reverse=True)[: top_k * 2]
        bm25_ids = [self.documents[i]["id"] for i in bm25_top_idx]

        query_vector = local_embed(query)
        qdrant_hits = self.client.query_points(collection_name=self.collection_name, query=query_vector, limit=top_k * 2).points
        qdrant_ids = [hit.payload["id"] for hit in qdrant_hits]

        fused_ids = self._rrf([bm25_ids, qdrant_ids])[:top_k]
        return [self.doc_map[doc_id] for doc_id in fused_ids if doc_id in self.doc_map]

