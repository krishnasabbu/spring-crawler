import os, json, asyncio
from typing import Dict
from ..config import MAX_FILE_CHARS, TEMPERATURE, INCLUDE_GLOBS, EXCLUDE_GLOBS
from ..utils import glob_files
from .llm import LLMClient
from ..prompts import FILE_PROMPT

def detect_language(path: str) -> str:
    p = path.lower()
    if p.endswith(".java"): return "java"
    if p.endswith(".xml"): return "xml"
    if p.endswith(".yml") or p.endswith(".yaml"): return "yaml"
    if p.endswith(".properties"): return "properties"
    if p.endswith("pom.xml"): return "xml"
    return "other"

def read_text(path: str, max_chars: int = None) -> str:
    with open(path, "r", encoding="utf-8", errors="ignore") as fh:
        data = fh.read()
    if max_chars and len(data) > max_chars:
        data = data[:max_chars]
    return data

async def summarize_file(llm: LLMClient, root: str, path: str) -> Dict:
    rel = os.path.relpath(path, root)
    content = read_text(path, MAX_FILE_CHARS)
    prompt = FILE_PROMPT.format(file_name=os.path.basename(path), rel_path=rel, language=detect_language(path), file_content=content)
    return await llm.chat_json(prompt)

async def run_summarization(project_path: str, out_dir: str) -> int:
    os.makedirs(out_dir, exist_ok=True)
    files = list(glob_files(project_path, INCLUDE_GLOBS, EXCLUDE_GLOBS))
    llm = LLMClient(temperature=TEMPERATURE)
    count = 0
    for path in files:
        try:
            data = await summarize_file(llm, project_path, path)
            with open(os.path.join(out_dir, os.path.basename(path) + ".json"), "w", encoding="utf-8") as fh:
                json.dump(data, fh, ensure_ascii=False, indent=2)
            count += 1
        except Exception as e:
            # you may log error here
            pass
    return count
