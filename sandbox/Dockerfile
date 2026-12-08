FROM python:3.12-slim
WORKDIR /sandbox
RUN pip install --no-cache-dir fastapi==0.115.6 uvicorn==0.34.0 pytest==8.3.4 httpx==0.28.1
COPY server.py .
RUN useradd --create-home --uid 10001 runner && mkdir -p /tmp/jobs && chown -R runner:runner /tmp/jobs /sandbox
USER runner
EXPOSE 8001
CMD ["uvicorn", "server:app", "--host", "0.0.0.0", "--port", "8001"]
