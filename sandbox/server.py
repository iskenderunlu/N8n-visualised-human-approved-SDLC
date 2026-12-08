"""Isolated test runner. Container must have no secrets, no outbound network and strict limits."""
import os, shutil, subprocess, tempfile, sys
from pathlib import Path
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

Path("/tmp/jobs").mkdir(parents=True, exist_ok=True)
app = FastAPI(title="SDLC Isolated Test Sandbox")
class FileItem(BaseModel):
    path: str = Field(min_length=1, max_length=180)
    content: str = Field(max_length=100_000)
class RunRequest(BaseModel):
    files: list[FileItem] = Field(min_length=1, max_length=25)

@app.get("/health")
def health(): return {"status":"ok"}

@app.post("/run-tests")
def run_tests(body: RunRequest):
    total = sum(len(f.content.encode("utf-8")) for f in body.files)
    if total > 500_000: raise HTTPException(413, "Project payload too large")
    with tempfile.TemporaryDirectory(prefix="sdlc-job-", dir="/tmp/jobs") as tmp:
        base = Path(tmp).resolve()
        for item in body.files:
            rel = Path(item.path)
            if rel.is_absolute() or ".." in rel.parts or not rel.parts:
                raise HTTPException(400, f"Unsafe path: {item.path}")
            dest = (base / rel).resolve()
            if base not in dest.parents:
                raise HTTPException(400, f"Unsafe path: {item.path}")
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(item.content, encoding="utf-8")
        if not (base / "tests").exists():
            return {"status":"not_run", "exit_code":None, "output":"No tests/ directory supplied."}
        env = {"PATH":"/usr/local/bin:/usr/bin:/bin", "HOME":"/tmp", "PYTHONDONTWRITEBYTECODE":"1", "PYTHONNOUSERSITE":"1"}
        try:
            proc = subprocess.run(
                [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider"],
                cwd=base, env=env, capture_output=True, text=True, timeout=25, check=False
            )
            output = (proc.stdout + "\n" + proc.stderr)[-12000:]
            return {"status":"passed" if proc.returncode == 0 else "failed", "exit_code":proc.returncode, "output":output}
        except subprocess.TimeoutExpired as exc:
            output = ((exc.stdout or "") + "\n" + (exc.stderr or ""))[-12000:]
            return {"status":"timeout", "exit_code":124, "output":output}
