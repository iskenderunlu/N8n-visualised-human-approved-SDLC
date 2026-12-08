from fastapi import FastAPI,HTTPException
from app.schemas import SoftwareRequest,ApprovalRequest,RejectionRequest
from app.services.orchestrator import create_project,get_project,approve_design,reject_design,generate_code,review_code,test_code,approve_release
app=FastAPI(title="AI SDLC Platform V3",version="3.0.0",description="Code generation, independent review, isolated tests and human approval gates.")
@app.get("/health")
def health(): return {"status":"ok","service":"ai-sdlc-platform","version":"3.0.0"}
@app.post("/api/projects")
async def new_project(req:SoftwareRequest):
    try:return await create_project(req)
    except Exception as e:raise HTTPException(502,detail=f"Planning agents failed: {e}")
@app.get("/api/projects/{pid}")
def status(pid):
    p=get_project(pid)
    if not p:raise HTTPException(404,"Project not found")
    return p
@app.post("/api/projects/{pid}/approve-design")
def approve(pid,body:ApprovalRequest):
    try:return approve_design(pid,body.reviewer,body.comment)
    except KeyError as e:raise HTTPException(404,str(e))
    except ValueError as e:raise HTTPException(409,str(e))
@app.post("/api/projects/{pid}/reject-design")
def reject(pid,body:RejectionRequest):
    try:return reject_design(pid,body.reviewer,body.reason)
    except KeyError as e:raise HTTPException(404,str(e))
    except ValueError as e:raise HTTPException(409,str(e))
@app.post("/api/projects/{pid}/generate-code")
async def generate(pid):
    try:return await generate_code(pid)
    except KeyError as e:raise HTTPException(404,str(e))
    except ValueError as e:raise HTTPException(409,str(e))
    except Exception as e:raise HTTPException(502,f"Code generation failed: {e}")
@app.post("/api/projects/{pid}/review")
async def review(pid):
    try:return await review_code(pid)
    except KeyError as e:raise HTTPException(404,str(e))
    except ValueError as e:raise HTTPException(409,str(e))
    except Exception as e:raise HTTPException(502,f"Code review failed: {e}")
@app.post("/api/projects/{pid}/run-tests")
async def tests(pid):
    try:return await test_code(pid)
    except KeyError as e:raise HTTPException(404,str(e))
    except ValueError as e:raise HTTPException(409,str(e))
    except Exception as e:raise HTTPException(502,f"Sandbox test execution failed: {e}")
@app.post("/api/projects/{pid}/approve-release")
def release(pid,body:ApprovalRequest):
    try:return approve_release(pid,body.reviewer,body.comment)
    except KeyError as e:raise HTTPException(404,str(e))
    except ValueError as e:raise HTTPException(409,str(e))
