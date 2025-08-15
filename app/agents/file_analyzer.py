import os
from ..config import SUMMARIES_DIR
from ..services.summarize import run_summarization

async def run(project_root: str) -> int:
    os.makedirs(SUMMARIES_DIR, exist_ok=True)
    return await run_summarization(project_root, SUMMARIES_DIR)
