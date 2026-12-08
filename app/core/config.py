import os
from pathlib import Path
LLM_MODE=os.getenv("LLM_MODE","demo").lower()
OLLAMA_URL=os.getenv("OLLAMA_URL","http://localhost:11434").rstrip("/")
OLLAMA_MODEL=os.getenv("OLLAMA_MODEL","qwen2.5-coder:3b")
SANDBOX_URL=os.getenv("SANDBOX_URL","http://localhost:8001").rstrip("/")
ARTIFACT_DIR=Path(os.getenv("ARTIFACT_DIR","./artifacts"))
ARTIFACT_DIR.mkdir(parents=True,exist_ok=True)
