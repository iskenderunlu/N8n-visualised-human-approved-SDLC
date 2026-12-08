from pathlib import Path
from app.schemas import GeneratedFiles
SYSTEM = "You are a senior Python engineer. Implement the approved requirements and architecture. Produce a small runnable FastAPI project and pytest tests. Never include secrets, shell commands, network download code, or deployment actions. Return JSON {files:[{path,content}]}."
ALLOWED_SUFFIXES={".py",".md",".txt",".toml",".yaml",".yml",".json"}
def validate_files(raw: dict) -> list[dict]:
    parsed=GeneratedFiles.model_validate(raw)
    result=[]; seen=set(); total=0
    for item in parsed.files:
        p=Path(item.path)
        if p.is_absolute() or ".." in p.parts or not p.parts or p.suffix not in ALLOWED_SUFFIXES:
            raise ValueError(f"Unsafe or unsupported generated path: {item.path}")
        normalized=p.as_posix()
        if normalized in seen: raise ValueError(f"Duplicate generated path: {normalized}")
        seen.add(normalized)
        total += len(item.content.encode("utf-8"))
        result.append({"path":normalized,"content":item.content})
    if total > 500_000: raise ValueError("Generated project exceeds 500 KB")
    if not any(x["path"].startswith("tests/") for x in result):
        raise ValueError("Developer Agent must generate tests/ files")
    if not any(x["path"] == "main.py" for x in result):
        raise ValueError("Developer Agent must generate main.py")
    return result
async def run(title: str, requirements: dict, architecture: dict, backlog: list, llm=None) -> list[dict]:
    if llm:
        raw=await llm(SYSTEM, f"Project: {title}\nRequirements: {requirements}\nArchitecture: {architecture}\nBacklog: {backlog}\nGenerate complete minimal implementation and pytest tests.")
        return validate_files(raw)
    demo={"files":[
      {"path":"main.py","content":"from fastapi import FastAPI, HTTPException\napp=FastAPI(title='Order Tracker')\nORDERS={'ORD-1001': {'status':'shipped'}}\n@app.get('/health')\ndef health(): return {'status':'ok'}\n@app.get('/orders/{order_id}')\ndef get_order(order_id: str):\n    order=ORDERS.get(order_id)\n    if order is None: raise HTTPException(status_code=404, detail='Order not found')\n    return {'order_id':order_id, **order}\n"},
      {"path":"requirements.txt","content":"fastapi==0.115.6\nuvicorn[standard]==0.34.0\npytest==8.3.4\nhttpx==0.28.1\n"},
      {"path":"tests/test_app.py","content":"from fastapi.testclient import TestClient\nfrom main import app\nclient=TestClient(app)\ndef test_health():\n    r=client.get('/health'); assert r.status_code==200\ndef test_known_order():\n    r=client.get('/orders/ORD-1001'); assert r.status_code==200 and r.json()['status']=='shipped'\ndef test_unknown_order():\n    assert client.get('/orders/MISSING').status_code==404\n"},
      {"path":"README.md","content":f"# {title}\n\nDemo implementation generated after human approval. Replace in-memory data with a database before production.\n"}
    ]}
    return validate_files(demo)
