import os, json, math
from typing import Dict, List
from .llm import LLMClient
from ..prompts import PROJECT_OVERVIEW_PROMPT


def load_jsons(dir_path: str) -> List[Dict]:
    docs = []
    for f in os.listdir(dir_path):
        if f.endswith(".json"):
            try:
                with open(os.path.join(dir_path, f), "r", encoding="utf-8") as fh:
                    docs.append(json.load(fh))
            except Exception:
                pass
    return docs


async def make_overview(project_name: str, summaries_dir: str, out_dir: str) -> str:
    os.makedirs(out_dir, exist_ok=True)
    llm = LLMClient()
    docs = load_jsons(summaries_dir)

    # batch inputs to stay within context
    CHUNK = 30
    final = {"project": {"name": project_name, "stats": {"files": len(docs)}}, "packages": [], "keyClasses": [],
             "components": [], "alertTypes": [], "endToEndFlows": [], "diagrams": {}}

    for i in range(0, len(docs), CHUNK):
        chunk = docs[i:i + CHUNK]
        prompt = PROJECT_OVERVIEW_PROMPT.format(project_name=project_name) + "\\n\\nINPUT_JSONS:\\n" + json.dumps(chunk,
                                                                                                                  ensure_ascii=False)
        part = await llm.chat_json(prompt)
        # merge lists uniquely
        for k in ["packages", "keyClasses", "components", "alertTypes", "endToEndFlows"]:
            if isinstance(part.get(k), list):
                seen = set(json.dumps(x, sort_keys=True) for x in final.get(k, []))
                for item in part[k]:
                    key = json.dumps(item, sort_keys=True)
                    if key not in seen:
                        final[k].append(item)
                        seen.add(key)
        if "diagrams" in part:
            final["diagrams"].update(part["diagrams"])

    out_path = os.path.join(out_dir, "project_overview.json")
    with open(out_path, "w", encoding="utf-8") as fh:
        json.dump(final, fh, ensure_ascii=False, indent=2)
    return out_path
