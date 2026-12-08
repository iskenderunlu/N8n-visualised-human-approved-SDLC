from typing import Literal
from pydantic import BaseModel, Field
class SoftwareRequest(BaseModel):
    title: str = Field(min_length=5,max_length=120)
    description: str = Field(min_length=20,max_length=4000)
    requester: str = Field(default="Demo User",max_length=120)
    priority: Literal["low","medium","high","critical"] = "medium"
class ApprovalRequest(BaseModel):
    reviewer: str = Field(min_length=2,max_length=120)
    comment: str = Field(default="",max_length=2000)
class RejectionRequest(ApprovalRequest):
    reason: str = Field(min_length=5,max_length=2000)
class GeneratedFile(BaseModel):
    path: str = Field(min_length=1,max_length=180)
    content: str = Field(max_length=100000)
class GeneratedFiles(BaseModel):
    files: list[GeneratedFile] = Field(min_length=1,max_length=25)
class ReviewFinding(BaseModel):
    severity: Literal["critical","high","medium","low","info"]
    file: str
    line: int | None = None
    finding: str
    recommendation: str
class ReviewResult(BaseModel):
    status: Literal["passed","needs_changes"]
    findings: list[ReviewFinding]
    summary: str

class Requirements(BaseModel):
    business_goal: str
    problem_statement: str
    functional_requirements: list[str]
    non_functional_requirements: list[str]
    assumptions: list[str]
    open_questions: list[str]

class Architecture(BaseModel):
    style: str
    components: list[dict]
    api_contract: list[dict]
    data_entities: list[dict]
    security: list[str]
