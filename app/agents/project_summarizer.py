import os
from ..config import MERGED_DIR
from ..services.merge_overview import make_overview


async def run(project_name: str, summaries_dir: str = None) -> str:
    out_path = await make_overview(project_name, summaries_dir or "artifacts/summaries", MERGED_DIR)
    return out_path
