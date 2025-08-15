import os, json, faiss, numpy as np
from typing import Dict, List
from ..config import USE_OPENAI_EMBEDDINGS, OPENAI_BASE_URL, OPENAI_EMBED_MODEL, OPENAI_API_KEY
from .llm import EmbeddingsClient
from sentence_transformers import SentenceTransformer

def _embed(texts: List[str]):
    if USE_OPENAI_EMBEDDINGS:
        ec = EmbeddingsClient(OPENAI_BASE_URL, OPENAI_EMBED_MODEL, OPENAI_API_KEY)
        vecs = ec.embed(texts)
        mat = np.array(vecs, dtype="float32")
    else:
        st = SentenceTransformer("all-MiniLM-L6-v2")
        mat = st.encode(texts, convert_to_numpy=True).astype("float32")
    # cosine norm
    mat = mat / (np.linalg.norm(mat, axis=1, keepdims=True) + 1e-12)
    return mat

def build_dual_indices(summaries_dir: str, overview_json_path: str, store_dir: str):
    os.makedirs(store_dir, exist_ok=True)

    # Overview index (single chunk)
    with open(overview_json_path, "r", encoding="utf-8") as fh:
        overview = json.load(fh)
    overview_text = json.dumps(overview, ensure_ascii=False)
    ov_mat = _embed([overview_text])
    ov_index = faiss.IndexFlatIP(ov_mat.shape[1])
    ov_index.add(ov_mat)
    faiss.write_index(ov_index, os.path.join(store_dir, "overview.faiss"))
    with open(os.path.join(store_dir, "overview_units.json"), "w", encoding="utf-8") as fh:
        json.dump([{"text": overview_text, "meta": "project_overview"}], fh, ensure_ascii=False, indent=2)

    # File index (one per file)
    units = []
    texts = []
    for f in os.listdir(summaries_dir):
        if f.endswith(".json"):
            with open(os.path.join(summaries_dir, f), "r", encoding="utf-8") as fh:
                doc = json.load(fh)
            units.append({"text": json.dumps(doc, ensure_ascii=False), "meta": doc.get("fileName") or f})
            texts.append(units[-1]["text"])
    if not texts:
        texts = ["{}"]
        units = [{"text":"{}", "meta":"empty"}]

    f_mat = _embed(texts)
    f_index = faiss.IndexFlatIP(f_mat.shape[1])
    f_index.add(f_mat)
    faiss.write_index(f_index, os.path.join(store_dir, "files.faiss"))
    with open(os.path.join(store_dir, "file_units.json"), "w", encoding="utf-8") as fh:
        json.dump(units, fh, ensure_ascii=False, indent=2)
