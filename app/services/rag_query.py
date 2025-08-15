import os, json, faiss, numpy as np
from typing import Dict, List
from ..config import USE_OPENAI_EMBEDDINGS, OPENAI_BASE_URL, OPENAI_EMBED_MODEL, OPENAI_CHAT_MODEL, OPENAI_API_KEY
from .llm import EmbeddingsClient, LLMClient
from sentence_transformers import SentenceTransformer

def _embed_query(q: str):
    if USE_OPENAI_EMBEDDINGS:
        ec = EmbeddingsClient(OPENAI_BASE_URL, OPENAI_EMBED_MODEL, OPENAI_API_KEY)
        v = np.array(ec.embed([q])[0], dtype="float32")
    else:
        st = SentenceTransformer("all-MiniLM-L6-v2")
        v = st.encode([q], convert_to_numpy=True)[0].astype("float32")
    v = v / (np.linalg.norm(v) + 1e-12)
    return v

def _search(index, units, qvec, k):
    D, I = index.search(qvec[None,:], k)
    hits = []
    for s, idx in zip(D[0].tolist(), I[0].tolist()):
        if idx < 0 or idx >= len(units): continue
        hits.append({"score": float(s), "meta": units[idx]["meta"], "text": units[idx]["text"]})
    return hits

def _build_prompt(question: str, files_ctx: List[Dict], overview_ctx: List[Dict]):
    def fmt(ctxs):
        lines = []
        for i, c in enumerate(ctxs):
            lines.append(f"[{i+1}] {c['meta']}\\n{c['text']}")
        return "\\n\\n".join(lines)
    return f"""You are a Spring alert-onboarding assistant.
Use the contexts to answer with **exact method names and file paths**.
If asked for a complete alert flow, outline Controller -> Service -> Repository -> Notification with precise methods.
Cite sources by their [index] per context block (A=file index, B=overview index).

Question:
{question}

Context A (file-level):
{fmt(files_ctx)}

Context B (project overview):
{fmt(overview_ctx)}
"""

def answer(store_dir: str, question: str, k: int = 6) -> Dict:
    f_index = faiss.read_index(os.path.join(store_dir, "files.faiss"))
    with open(os.path.join(store_dir, "file_units.json"), "r", encoding="utf-8") as fh:
        f_units = json.load(fh)
    o_index = faiss.read_index(os.path.join(store_dir, "overview.faiss"))
    with open(os.path.join(store_dir, "overview_units.json"), "r", encoding="utf-8") as fh:
        o_units = json.load(fh)

    qvec = _embed_query(question)
    top_files = _search(f_index, f_units, qvec, k)
    top_overview = _search(o_index, o_units, qvec, min(3,k))

    prompt = _build_prompt(question, top_files, top_overview)
    llm = LLMClient()
    import asyncio
    # Freeform answer: some servers may not support response_format=json for arbitrary answers
    ans = asyncio.get_event_loop().run_until_complete(llm.chat_json(prompt))
    # If model returned dict, return as-is; else wrap
    return {"files": top_files, "overview": top_overview, "answer": ans}
