# Local validation record

Validation performed in this workspace on 26 December 2026. Live checks below use observed command/API results only.

| Check | Result |
|---|---|
| Python bytecode compilation | Passed in the earlier validation pass |
| Test suite (`.venv\\Scripts\\python.exe -m pytest -q`) | 35 passed, 0 failed (20.57s) |
| Ruff | Passed in the earlier validation pass |
| Training | Completed; AUC 0.798, F1 0.495 |
| Docker Desktop engine | Started; Docker Engine 29.10.2, Compose 5.7.0 |
| FastAPI image build | Passed; built `ai381-lab6-fastapi:local` |
| FastAPI container | Running and health status `healthy` |
| FastAPI live `/predict` | Passed; probability 0.827, model version `local` |
| Existing MLflow `/health` | HTTP 200 |
| Docker Compose config | Base and vLLM profiles parsed successfully |
| GitHub Actions YAML | 7 workflow files parsed successfully |
| Dashboard and model metadata JSON | Parsed successfully in the earlier validation pass |

## Not verified in this run

- **vLLM and benchmark:** `Qwen/Qwen3-0.6B` was started twice. The first model download failed with a Hugging Face Xet CAS transport error. The project config now sets `HF_HUB_DISABLE_XET=1` to retry through standard HTTP, but `/v1/models` still did not become available. No benchmark requests completed, so TTFT and tokens/sec remain unreported.
- **RAG Agent and end-to-end tool trace:** Local retrieval and prediction code is present. An MLflow-traced retrieval/prediction call was attempted against the live FastAPI container, but the tool request timed out. There is no verified end-to-end trace, LLM span, or token-count evidence.
- **Golden evaluation:** Not run because no live LLM endpoint became available. No evaluation score was generated.
- **Prometheus and Grafana:** A real gateway scrape configuration was added. Official image pulls timed out through Docker's network proxy, so no Prometheus target or Grafana dashboard was verified live.
- **Azure:** Workflow YAML parses, but `az`, `gh`, Azure identity variables, and GitHub credentials were not available. No deployment was run and no endpoint exists from this session.
- **Rubric:** The PDF could not be read by available local PDF tooling; a page-by-page comparison is still outstanding.

The Docker FastAPI container and the pre-existing Lab 3 MLflow container were left running. Reports do not label blocked steps as successful.
