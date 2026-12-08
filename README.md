# AI SDLC Platform V3

An open-source, agent-assisted software development lifecycle (SDLC) prototype. V3 takes a project request through requirements analysis, architecture design, human approval, code generation, independent review, isolated tests, and a final human release decision.

> **Safety boundary:** AI agents can generate and inspect code, but they cannot approve a production release or deploy to production. Design approval and release approval remain human decisions.

## Highlights

- **Requirements Agent** turns a project request into structured, testable requirements.
- **Architecture Agent** proposes an application architecture, API contract, data entities, and security considerations.
- **Planning Agent** creates an initial implementation backlog.
- **Developer Agent** generates a multi-file Python project and pytest tests. It supports Ollama (`qwen2.5-coder:3b`) or a deterministic demo mode.
- **Code Review Agent** performs Python AST/syntax checks and heuristic checks for potentially unsafe patterns and hard-coded secrets. An additional LLM review can be enabled with Ollama.
- **QA Sandbox** runs generated tests in a separate, constrained Docker container.
- **Human approval gates** prevent code generation before design approval and prevent release readiness until both review and tests pass.
- **n8n workflow** provides webhook-based visual orchestration.
- **FastAPI** exposes the platform API and interactive OpenAPI documentation.

## Architecture

```text
                         Human / Product Team
                         |                 |
                  Design approval     Release approval
                         |                 ^
                         v                 |
+------------------- FastAPI ------------------------------+
|                    Orchestrator                           |
|  Requirements -> Architecture -> Planning                 |
|                          |                                |
|                    Human design gate                      |
|                          |                                |
|                    Developer Agent                        |
|                          |                                |
|               Independent Code Review                     |
|                          |                                |
|                  Isolated QA Sandbox                       |
|                          |                                |
|                 Human release gate -----------------------+
+-----------------------------------------------------------+
       |                 |                    |
   LLM Adapter       Artifacts             n8n Webhooks
       |
   Ollama (local)

Supporting services: PostgreSQL (used by n8n), Docker Compose
```

### Main components

| Component | Responsibility |
|---|---|
| FastAPI | HTTP API, request validation, and API documentation |
| Orchestrator | Agent coordination, project state transitions, and approval gates |
| Agents | Requirements, architecture, planning, development, review, QA planning, and DevOps planning |
| LLM adapter | Provider boundary for model-backed agent calls; V3 currently implements Ollama |
| Artifacts | JSON project state and generated project files |
| Sandbox | Runs generated pytest suites in a separate container |
| n8n | Webhook-based workflow interface |
| PostgreSQL | Database service used by n8n; V3 project state is stored in JSON artifacts |

## Project lifecycle

1. Create a project with `POST /api/projects`.
2. The Requirements and Architecture agents produce structured outputs.
3. A human reviews and approves the design.
4. The Planning Agent provides an initial backlog.
5. The Developer Agent generates source files and tests.
6. The Code Review Agent checks the generated files.
7. The Sandbox executes the generated tests.
8. A human can approve release readiness only when code review and tests have both passed.
9. The project reaches `ready_for_manual_release`. **No deployment is performed.**

## Publish to GitHub

Create an empty repository on GitHub (do not initialize it with a README, license, or `.gitignore`, because those files are already included here). Then, from the project root, run:

```bash
git init -b main
git add .
git status
git commit -m "Prepare AI SDLC Platform V3"
git remote add origin https://github.com/<YOUR_USERNAME>/<YOUR_REPOSITORY>.git
git push -u origin main
```

Replace the remote URL with your repository URL. Review `git status` before committing and make sure that `.env`, credentials, local artifacts, and generated caches are not staged. The included `.gitignore` excludes these local files.

## Requirements

- Docker Desktop with Docker Compose support
- Git
- Internet access for the initial container image downloads
- For local LLM mode: Ollama installed on the host and sufficient memory/disk for the selected model

The project can first be run in demo mode without a paid API key or a locally installed LLM.

## Quick start (demo mode)

```bash
cd ai_sdlc_platform_v3
cp .env.example .env
docker compose up -d --build
docker compose ps
```

Open:

- FastAPI / Swagger UI: <http://localhost:8000/docs>
- FastAPI health check: <http://localhost:8000/health>
- n8n: <http://localhost:5678>

The default configuration uses `LLM_MODE=demo`. It does not require an external LLM API key.

## Create a project through the API

You can use the included `sample-request.json` file:

```bash
curl -X POST http://localhost:8000/api/projects \
  -H 'Content-Type: application/json' \
  --data @sample-request.json
```

Save the returned `project_id`, then use it in the following requests.

### 1. Approve the design

```bash
curl -X POST "http://localhost:8000/api/projects/<PROJECT_ID>/approve-design" \
  -H 'Content-Type: application/json' \
  -d '{"reviewer":"Product Owner","comment":"Design approved"}'
```

To reject the design instead:

```bash
curl -X POST "http://localhost:8000/api/projects/<PROJECT_ID>/reject-design" \
  -H 'Content-Type: application/json' \
  -d '{"reviewer":"Product Owner","reason":"Requirements need clarification"}'
```

A rejected project cannot proceed to code generation.

### 2. Generate code

```bash
curl -X POST "http://localhost:8000/api/projects/<PROJECT_ID>/generate-code"
```

Generated files are written under `artifacts/generated/<PROJECT_ID>/`. The platform validates generated paths, file extensions, duplicate paths, payload size, and the presence of `main.py` and a `tests/` directory.

### 3. Run code review

```bash
curl -X POST "http://localhost:8000/api/projects/<PROJECT_ID>/review"
```

The review status is `passed` or `needs_changes`. The heuristic review is not a complete security audit and does not replace human review.

### 4. Run isolated tests

```bash
curl -X POST "http://localhost:8000/api/projects/<PROJECT_ID>/run-tests"
```

The generated tests run in the separate Sandbox container, not in the API container.

### 5. Approve release readiness

```bash
curl -X POST "http://localhost:8000/api/projects/<PROJECT_ID>/approve-release" \
  -H 'Content-Type: application/json' \
  -d '{"reviewer":"Release Manager","comment":"Approved for manual release"}'
```

This endpoint requires both the independent code review and sandbox test results to be `passed`. It only marks the project as ready for a **manual** release; it does not deploy anything.

## Enable local Ollama generation

Install Ollama on the host, then pull and start the model:

```bash
ollama pull qwen2.5-coder:3b
ollama serve
```

Edit `.env`:

```dotenv
LLM_MODE=ollama
OLLAMA_URL=http://host.docker.internal:11434
OLLAMA_MODEL=qwen2.5-coder:3b
```

Rebuild/restart the API:

```bash
docker compose up -d --build sdlc-api
```

Ollama runs on the host; the API container reaches it through `host.docker.internal`. Model performance depends on available memory and hardware. Start with demo mode to validate the workflow before enabling local model inference.

## Import the n8n workflow

1. Open <http://localhost:5678> and create the local n8n owner account.
2. In n8n, choose **Workflows → Import from File**.
3. Select `n8n/sdlc-v3-workflow.json`.
4. Configure and activate the workflow as needed.

The workflow exposes separate webhook steps for project creation, design approval, code generation, code review, test execution, and release approval. Use `/webhook-test/` URLs while testing a workflow and `/webhook/` URLs after activating it.

**Security warning:** The included n8n webhooks are intended for local demonstration and do not implement authentication or authorization. Do not expose them to the public internet without adding authentication, role-based access control, request/signature validation, and rate limiting.

## Run tests locally

Create and activate a virtual environment, install dependencies, and run pytest:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m pytest -q
```

The platform test suite mocks the Sandbox HTTP call for its end-to-end state-transition test. The Sandbox service itself can be tested separately through its `/run-tests` endpoint.

## Stop the services

```bash
docker compose down
```

To remove the n8n and PostgreSQL data volumes as well:

```bash
docker compose down -v
```

This permanently deletes the data stored in those Docker volumes.

## Security considerations and limitations

- Treat all LLM output as untrusted input. V3 validates generated paths, file types, file count, and payload size before writing files.
- The Sandbox uses a separate container, a non-root user, a read-only root filesystem, dropped Linux capabilities, `no-new-privileges`, resource limits, and an internal Docker network without outbound internet access.
- Container isolation reduces risk but is not a complete security boundary. Do not run untrusted generated code directly on your host. A hardened production sandbox may require stronger isolation, such as dedicated worker hosts or microVMs.
- The Code Review Agent uses static heuristics and optional model review. It is not a substitute for a professional security audit, SAST, dependency scanning, or human code review.
- n8n demo webhooks do not include authentication or authorization.
- V3 stores project state in JSON files under `artifacts/`; PostgreSQL is currently used by n8n, not as the SDLC project's state database.
- GitHub branch/commit/PR automation and CI integration are planned for a later version.
- No agent performs production deployment.

## Verification status

The V3 source bundle was previously validated with the following checks:

- Python test suite: 5 tests passed.
- Demo-generated project: 3 pytest tests passed when run through the isolated test service.
- n8n workflow JSON and Docker Compose YAML were parsed successfully.
- A full `docker compose up` could not be verified in the build environment because a Docker daemon was unavailable. Run the Quick start steps on your machine to verify your local Docker installation.

Re-run the tests after making changes; the verification notes above describe the baseline validation of this project version.

## Repository structure

```text
ai_sdlc_platform_v3/
├── app/
│   ├── agents/
│   ├── core/
│   ├── services/
│   ├── main.py
│   └── schemas.py
├── artifacts/
├── n8n/
│   └── sdlc-v3-workflow.json
├── sandbox/
├── tests/
├── .env.example
├── docker-compose.yml
├── Dockerfile
├── LICENSE
├── README.md
└── requirements.txt
```

## License

This project is licensed under the MIT License. See [LICENSE](LICENSE).
