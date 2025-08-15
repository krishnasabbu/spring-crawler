import os, json, httpx, asyncio
from typing import Optional, Dict, List
from ..config import OPENAI_API_KEY, OPENAI_BASE_URL, OPENAI_CHAT_MODEL, OPENAI_EMBED_MODEL

class LLMClient:
    def __init__(self, base_url: str = OPENAI_BASE_URL, model: str = OPENAI_CHAT_MODEL, api_key: Optional[str] = OPENAI_API_KEY, temperature: float = 0.0):
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.api_key = api_key
        self.temperature = temperature

    async def chat_json(self, prompt: str) -> Dict:
        headers = {"Content-Type": "application/json"}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        payload = {
            "model": self.model,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": self.temperature,
            "response_format": {"type": "json_object"}
        }
        url = f"{self.base_url}/chat/completions"
        async with httpx.AsyncClient(timeout=240.0) as client:
            r = await client.post(url, headers=headers, json=payload)
            r.raise_for_status()
            data = r.json()
            content = data["choices"][0]["message"]["content"]
            return json.loads(content)

class EmbeddingsClient:
    def __init__(self, base_url: str = OPENAI_BASE_URL, model: str = OPENAI_EMBED_MODEL, api_key: Optional[str] = OPENAI_API_KEY):
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.api_key = api_key

    def embed(self, texts: List[str]):
        headers = {"Content-Type": "application/json"}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        payload = {"model": self.model, "input": texts}
        url = f"{self.base_url}/embeddings"
        with httpx.Client(timeout=180.0) as client:
            r = client.post(url, headers=headers, json=payload)
            r.raise_for_status()
            data = r.json()
            return [d["embedding"] for d in data["data"]]
