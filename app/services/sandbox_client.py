import httpx
from app.core.config import SANDBOX_URL
async def run_tests(files: list[dict]) -> dict:
    async with httpx.AsyncClient(timeout=40) as client:
        response=await client.post(f"{SANDBOX_URL}/run-tests",json={"files":files})
        response.raise_for_status()
        return response.json()
