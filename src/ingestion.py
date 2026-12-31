import glob
import os
import re
import hashlib
import math
from typing import List, Dict
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct
from src.config import QDRANT_URL, QDRANT_COLLECTION

VECTOR_DIM = 256

def local_embed(text: str) -> List[float]:
    vec = [0.0] * VECTOR_DIM
    tokens = re.findall(r"[a-z0-9_.-]+", text.lower())
    for tok in tokens:
        h = int(hashlib.md5(tok.encode("utf-8")).hexdigest(), 16)
        idx = h % VECTOR_DIM
        sign = 1.0 if ((h >> 8) & 1) == 0 else -1.0
        vec[idx] += sign
    norm = math.sqrt(sum(v * v for v in vec)) or 1.0
    return [v / norm for v in vec]

def load_runbooks(runbooks_dir: str = "data/runbooks") -> List[Dict]:
    docs = []
    for path in sorted(glob.glob(os.path.join(runbooks_dir, "*.md"))):
        filename = os.path.basename(path)
        doc_id = filename.split("_")[0]
        with open(path, "r", encoding="utf-8") as f:
            text = f.read().strip()
        first_line = text.splitlines()[0].lstrip("# ").strip()
        docs.append({"id": doc_id, "title": first_line, "text": text})
    return docs

def index_runbooks(docs: List[Dict], client: QdrantClient) -> None:
    if client.collection_exists(QDRANT_COLLECTION):
        client.delete_collection(QDRANT_COLLECTION)

    client.create_collection(
        collection_name=QDRANT_COLLECTION,
        vectors_config=VectorParams(size=VECTOR_DIM, distance=Distance.COSINE),
    )

    points = [
        PointStruct(id=idx, vector=local_embed(doc["text"]), payload=doc)
        for idx, doc in enumerate(docs)
    ]
    client.upsert(collection_name=QDRANT_COLLECTION, points=points)
    print(f"Indexed {len(points)} runbooks into Qdrant collection '{QDRANT_COLLECTION}' (local embeddings).")

if __name__ == "__main__":
    client = QdrantClient(location=QDRANT_URL) if QDRANT_URL == ":memory:" else QdrantClient(url=QDRANT_URL)
    docs = load_runbooks()
    index_runbooks(docs, client)
