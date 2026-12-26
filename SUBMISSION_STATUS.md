# Lab 6 submission status

Updated 26 December 2026. This report distinguishes checked-in implementation from live evidence. No benchmark or cloud result is invented.

## Completed and verified in this workspace

| Requirement | Evidence |
|---|---|
| Project tests | `python -m pytest -q`: 35 passed, 0 failed |
| FastAPI Docker image and service | Image `ai381-lab6-fastapi:local` built; container `ai381-lab6-fastapi` reports healthy |
| Live FastAPI prediction | `POST http://127.0.0.1:8081/predict` returned probability 0.827 for the saved test input |
| MLflow service reachability | `GET http://127.0.0.1:5000/health` returned HTTP 200 |
| Training | Completed on supplied data: AUC 0.798, F1 0.495 |
| CI workflow structure | All 7 GitHub Actions YAML files parsed successfully |
| Monitoring configuration | Prometheus scrape config points to `llm-gateway:8001`; dashboard JSON is present and was previously parsed |
| Docker Compose configuration | Base and vLLM profiles parsed successfully |

The Docker engine was installed from Docker's official signed installer and started. Existing Lab 3 MLflow was preserved.

## Implemented but not live-verified

- vLLM is configured for `Qwen/Qwen3-0.6B`. Its first startup failed while downloading model weights from Hugging Face Xet CAS. A retry adds `HF_HUB_DISABLE_XET=1`; the model API did not become ready during this run. No benchmark values were recorded.
- The MLflow health endpoint works and the `lab6-agent` experiment creation was reported by the client. A real Retrieval plus prediction-tool trace attempt timed out while calling the FastAPI tool endpoint; no end-to-end trace or token-count evidence was captured. No LLM span was produced.
- Prometheus and Grafana image pulls timed out through Docker's network proxy. Neither monitoring container nor live dashboard was verified.
- Golden-set evaluation requires the live LLM endpoint and was not run. No evaluation score is reported.
- `llm-deploy.yml` and all other workflows parse as YAML. Azure CLI, GitHub CLI, Azure OIDC credentials, and GitHub secrets were unavailable, so no Azure deployment or public endpoint was attempted.

## Remaining submission items

1. Obtain a working vLLM model endpoint, then run the concurrency 1 and 4 benchmark and golden-set evaluation. Capture the resulting MLflow spans and token counts.
2. Retry Prometheus/Grafana image pulls on a network that can reach Docker Hub, then verify target health and panels.
3. Configure the repository's Azure OIDC identity and GitHub secrets, run the workflow, and record the endpoint only if deployment and its health check pass.
4. Record and submit the required 5–8 minute video using the student's own identity, voice, and course profile.
5. Complete the rubric comparison against the official handout. The supplied PDF was not readable by the local PDF tooling used in this session, so the current comparison is based on the project files and prior notes, not a page-by-page PDF check.

See `LOCAL_VALIDATION.md`, `reports/benchmark_status.json`, and `COST.md` for detailed evidence and limitations.
