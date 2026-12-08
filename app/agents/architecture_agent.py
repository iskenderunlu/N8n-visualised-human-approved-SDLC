from app.schemas import Architecture

async def run(requirements: dict, llm=None) -> dict:
    if llm:
        raw = await llm("You are a pragmatic software architect. Design a secure, testable architecture.",
            "Return JSON keys: style, components (array of objects), api_contract (array of objects), data_entities (array of objects), security (array). Requirements: " + str(requirements))
        return Architecture.model_validate(raw).model_dump()
    return Architecture(style="Modular monolith with REST API", components=[
        {"name":"Web UI","responsibility":"Customer-facing search form"},
        {"name":"FastAPI","responsibility":"Validation and business logic"},
        {"name":"Database","responsibility":"Records and status history"},
        {"name":"Integration Adapter","responsibility":"ERP/CRM boundary"}],
        api_contract=[{"method":"GET","path":"/api/records/{record_id}","purpose":"Get current record status"},
                      {"method":"PATCH","path":"/api/records/{record_id}/status","purpose":"Update status for authorized staff"}],
        data_entities=[{"name":"Record","fields":["id","customer_reference","status","updated_at"]},
                       {"name":"StatusHistory","fields":["id","record_id","status","changed_at"]}],
        security=["Privileged operations require authentication.","Validate input with typed schemas.","Add rate limiting, audit logs and secrets management before production."]
    ).model_dump()
