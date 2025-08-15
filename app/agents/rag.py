import os
from ..config import INDEX_DIR, SUMMARIES_DIR
from ..services.index_store import build_dual_indices

def build_indices(summaries_dir: str, overview_json_path: str) -> str:
    os.makedirs(INDEX_DIR, exist_ok=True)
    build_dual_indices(summaries_dir, overview_json_path, INDEX_DIR)
    return INDEX_DIR
