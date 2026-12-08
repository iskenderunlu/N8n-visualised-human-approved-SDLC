"""Single provider adapter. Model output is always treated as untrusted data."""
import json, httpx
from app.core.config import LLM_MODE, OLLAMA_URL, OLLAMA_MODEL
class LLMError(RuntimeError): pass
async def generate_json(system_prompt: str, user_prompt: str) -> dict:
    if LLM_MODE != "ollama": raise LLMError("LLM_MODE is not ollama")
    prompt=f"SYSTEM:\n{system_prompt}\n\nUSER:\n{user_prompt}\n\nReturn only valid JSON. No Markdown fences."
    try:
        async with httpx.AsyncClient(timeout=180) as client:
            r=await client.post(f"{OLLAMA_URL}/api/generate",json={"model":OLLAMA_MODEL,"prompt":prompt,"stream":False,"format":"json","options":{"temperature":0.1}})
            r.raise_for_status()
            return json.loads(r.json()["response"])
    except Exception as exc: raise LLMError(f"Ollama request failed: {exc}") from exc
