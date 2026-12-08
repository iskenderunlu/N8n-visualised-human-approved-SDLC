from app.schemas import Requirements, SoftwareRequest


async def run(req: SoftwareRequest, llm=None) -> dict:
    if llm:
        raw = await llm(
            "You are a senior business analyst. Produce concise, testable requirements.",
            "Return JSON keys: business_goal, problem_statement, functional_requirements (array), "
            "non_functional_requirements (array), assumptions (array), open_questions (array). "
            f"Request: {req.model_dump_json()}",
        )
        return Requirements.model_validate(raw).model_dump()

    return Requirements(
        business_goal=f"Deliver a measurable solution for {req.title}",
        problem_statement=req.description,
        functional_requirements=[
            "Users must be able to look up a record using its unique identifier.",
            "The current status must be displayed for a valid record.",
            "A clear error must be returned when a record cannot be found.",
            "Authorized users must be able to update a record's status.",
        ],
        non_functional_requirements=[
            "The target API response time should be under two seconds under normal load.",
            "Inputs must be validated and errors handled securely.",
            "Personal data must not be written to logs unnecessarily.",
        ],
        assumptions=[
            "The first release will support a single language.",
            "ERP integration is planned for a later iteration.",
        ],
        open_questions=[
            "Which system will be the source of truth?",
            "How will user identities be authenticated?",
        ],
    ).model_dump()
