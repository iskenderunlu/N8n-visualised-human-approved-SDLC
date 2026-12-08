import json, uuid
from pathlib import Path
from app.core.config import ARTIFACT_DIR, LLM_MODE
from app.core.llm import generate_json
from app.agents.requirements_agent import run as requirements_run
from app.agents.architecture_agent import run as architecture_run
from app.agents.planning_agent import run as planning_run
from app.agents.qa_agent import run as qa_run
from app.agents.devops_agent import run as devops_run
from app.agents.developer_agent import run as developer_run
from app.agents.code_review_agent import run as review_run
from app.services.sandbox_client import run_tests as sandbox_run
PROJECTS={}
def llm_adapter(): return generate_json if LLM_MODE=="ollama" else None
def persist(p): (ARTIFACT_DIR/f"project_{p['project_id']}.json").write_text(json.dumps(p,ensure_ascii=False,indent=2),encoding="utf-8")
def get_project(pid):
    if pid in PROJECTS:return PROJECTS[pid]
    f=ARTIFACT_DIR/f"project_{pid}.json"
    if f.exists():
        p=json.loads(f.read_text(encoding="utf-8"));PROJECTS[pid]=p;return p
    return None
async def create_project(req):
    pid=str(uuid.uuid4())[:8]; llm=llm_adapter()
    requirements=await requirements_run(req,llm)
    architecture=await architecture_run(requirements,llm)
    p={"project_id":pid,"title":req.title,"status":"awaiting_design_approval","request":req.model_dump(),"requirements":requirements,"architecture":architecture,"backlog":planning_run(requirements,architecture),"test_plan":qa_run([]),"devops_plan":devops_run(),"files":[],"review":None,"test_result":None,"approvals":{}}
    PROJECTS[pid]=p;persist(p);return p
def require(pid, expected):
    p=get_project(pid)
    if not p: raise KeyError("Project not found")
    if p["status"] not in expected: raise ValueError(f"Invalid state {p['status']}; expected one of {expected}")
    return p
def approve_design(pid, reviewer, comment):
    p=require(pid,["awaiting_design_approval"]);p["approvals"]["design"]={"reviewer":reviewer,"comment":comment};p["status"]="design_approved";persist(p);return p
def reject_design(pid, reviewer, reason):
    p=require(pid,["awaiting_design_approval"]);p["approvals"]["design"]={"reviewer":reviewer,"reason":reason};p["status"]="rejected";persist(p);return p
async def generate_code(pid):
    p=require(pid,["design_approved"])
    files=await developer_run(p["title"],p["requirements"],p["architecture"],p["backlog"],llm_adapter())
    out=ARTIFACT_DIR/"generated"/pid
    for f in files:
        dest=(out/f["path"]).resolve()
        if out.resolve() not in dest.parents: raise ValueError("Generated path escaped project directory")
        dest.parent.mkdir(parents=True,exist_ok=True);dest.write_text(f["content"],encoding="utf-8")
    p["files"]=files;p["status"]="code_generated";p["generated_project_path"]=str(out);persist(p);return p
async def review_code(pid):
    p=require(pid,["code_generated","reviewed_needs_changes","review_passed","tests_failed","tests_passed","quality_gates_passed"])
    review=await review_run(p["files"],llm_adapter());p["review"]=review
    p["status"] = ("quality_gates_passed" if review["status"] == "passed" and (p.get("test_result") or {}).get("status") == "passed" else ("review_passed" if review["status"] == "passed" else "reviewed_needs_changes"))
    persist(p);return p
async def test_code(pid):
    p=require(pid,["code_generated","reviewed_needs_changes","review_passed","tests_failed","tests_passed","quality_gates_passed"])
    result=await sandbox_run(p["files"]);p["test_result"]=result
    p["status"] = ("quality_gates_passed" if result["status"] == "passed" and (p.get("review") or {}).get("status") == "passed" else ("tests_passed" if result["status"] == "passed" else "tests_failed"))
    persist(p);return p
def approve_release(pid, reviewer, comment):
    p=get_project(pid)
    if not p: raise KeyError("Project not found")
    if not ((p.get("review") or {}).get("status") == "passed" and (p.get("test_result") or {}).get("status") == "passed"):
        raise ValueError("Both independent code review and sandbox tests must pass before release approval")
    p["approvals"]["release"]={"reviewer":reviewer,"comment":comment};p["status"]="ready_for_manual_release";persist(p);return p
