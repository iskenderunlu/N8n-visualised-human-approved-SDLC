# Contributing

Thanks for considering a contribution to AI SDLC Platform V3.

## Development setup

1. Install Python 3.12 or later and Docker Compose.
2. Create a virtual environment: `python3 -m venv .venv`.
3. Activate it and install dependencies: `pip install -r requirements.txt`.
4. Run the test suite: `python -m pytest -q`.

## Pull request guidelines

- Keep changes focused and explain the motivation in the pull request.
- Add or update tests for behavior changes.
- Do not commit `.env` files, credentials, generated artifacts, or local caches.
- Preserve the human approval gates. Agents must not approve or perform production deployments.
- Treat model-generated content as untrusted input and preserve the Sandbox boundary.
- Update `README.md` when setup steps, configuration, endpoints, or limitations change.

## Reporting issues

Include the steps to reproduce, expected behavior, actual behavior, relevant logs, and your environment details. Remove secrets and personal data from logs before sharing them.
