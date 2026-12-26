# AI381 Lab 6 — LLM and Agent

**AI381 Machine Learning Operations · Dr. Tariq Al-Omari · JUST · Fall 2026/27**

This project extends the supplied Lab 5 churn API. It adds a CPU-served LLM, bilingual retrieval, an agent that can call the existing `/predict` endpoint, MLflow tracing, a golden-set evaluation gate, input guardrails, and Prometheus/Grafana metrics.

## Execution evidence from this workspace

On 26 December 2026, the project tests passed (35/35). Docker Desktop was started, the project FastAPI image was built, and a container health check plus a real `/predict` call succeeded (`churn_probability: 0.827`). The existing MLflow service health check returned HTTP 200.

The vLLM CPU server for `Qwen/Qwen3-0.6B` did not expose a ready API. The first model download failed at Hugging Face Xet CAS; a retry with `HF_HUB_DISABLE_XET=1` remained unavailable. Therefore no benchmark or live LLM evaluation result is present. The MLflow tracing tool request timed out, and official Prometheus/Grafana image pulls timed out through the Docker proxy. Azure was not deployed because Azure CLI/GitHub credentials were unavailable. See [SUBMISSION_STATUS.md](SUBMISSION_STATUS.md), [LOCAL_VALIDATION.md](LOCAL_VALIDATION.md), and [reports/benchmark_status.json](reports/benchmark_status.json) for evidence and remaining work.

> The company and policy documents in `llm/docs/` are fictional teaching data. Do not enter real customer names, phone numbers, national IDs, email addresses, or payment details.

## Lab 6 requirements covered in this repository

| Handout task | Implementation |
|---|---|
| vLLM CPU model around 0.6B; OpenAI-compatible API | `llm/Dockerfile.vllm`, `llm/docker-compose.yml` (`vllm` profile), Qwen3-0.6B |
| TTFT and tokens/s at concurrency 1 and 4 | `llm/benchmark.py` (also supports JSON output) |
| Azure Container Apps, OIDC, 2 vCPU, 4 GiB, scale-to-zero | `.github/workflows/llm-deploy.yml` |
| Arabic + English RAG with the Lab 5 `/predict` tool | `llm/retrieval.py`, `llm/agent.py`, `llm/docs/` |
| MLflow retrieval, LLM and tool traces | `llm/agent.py`, `setup_tracing()` |
| At least 20 golden questions, including 5 Arabic; exact match + LLM judge; CI threshold | `llm/eval/golden.jsonl`, `llm/eval/run_eval.py`, `.github/workflows/llm-eval.yml` |
| Input length + PII guardrails; prompt-injection refusal | `llm/guardrails.py`, `llm/tests/` |
| Token + latency dashboard and cost notes | `monitoring/dashboard.json`, `monitoring/values-llm.yaml`, `COST.md` |

## 1. Windows setup — official vLLM CPU path

Prerequisites: Docker Desktop with Linux containers and about 8 GB free RAM for the local model run; Python 3.12; Git. No GPU is used or required.

Open PowerShell in the repository root:

```powershell
Copy-Item llm/.env.vllm.example llm/.env
python -m venv .venv
.\.venv\Scripts\Activate.ps1
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
python -m pip install --upgrade pip
pip install -r requirements-dev.txt -r requirements-llm.txt
```

Start the Lab 5 churn API in PowerShell window 1:

```powershell
python -m src.train.train
uvicorn src.app.main:app --host 0.0.0.0 --port 8080
```

Check it in another window:

```powershell
Invoke-RestMethod http://localhost:8080/health
```

Start vLLM CPU and the gateway in PowerShell window 2:

```powershell
docker compose --env-file llm/.env -f llm/docker-compose.yml --profile vllm up -d vllm llm-gateway
docker compose --env-file llm/.env -f llm/docker-compose.yml logs -f vllm
```

The first start downloads the model. Wait until the vLLM service is ready, then check:

```powershell
Invoke-RestMethod http://localhost:8001/health
Invoke-RestMethod http://localhost:8001/v1/models
```

If PowerShell blocks virtual-environment activation, run the `Set-ExecutionPolicy` command above in that same window, then activate again.

### Ollama fallback

The handout names Ollama as a fallback. Use it only if the vLLM CPU image cannot run on the laptop, and say clearly in the video that you used the fallback rather than claiming the vLLM checkpoint. The fallback configuration and image are retained in `llm/docker-compose.yml` and `llm/Dockerfile`.

## 2. Run the RAG agent and the ML model tool

In a PowerShell window with the virtual environment active:

```powershell
$env:LLM_BASE_URL = "http://localhost:8001/v1"
$env:LLM_MODEL = "Qwen/Qwen3-0.6B"
$env:CHURN_API_URL = "http://localhost:8080"
python -m llm.agent "How much does the Fiber 100 plan cost per month?"
```

Then ask a question that needs the ML tool:

```powershell
python -m llm.agent "Estimate churn for a customer with 5 months tenure, monthly charges 89.9, month-to-month contract, fiber internet and 3 support calls."
```

The second answer should include a `predict_churn` tool call and a probability returned by the running Lab 5 model. Use the value from your own run; do not copy a made-up probability into a report.

## 3. Benchmark local vLLM

The benchmark warms up the model, then runs concurrency 1 and 4. It records median and worst TTFT, aggregate tokens/second, and can save the measurements as JSON:

```powershell
python -m llm.benchmark --base-url http://localhost:8001/v1 --model Qwen/Qwen3-0.6B --requests 8 --json-out reports/laptop_benchmark.json
```

Copy the measured rows into `COST.md`. Keep the JSON file as evidence. Results depend on laptop CPU, memory, Docker settings, and model warm-up.

## 4. MLflow tracing

Start the MLflow server in PowerShell window 3:

```powershell
mlflow server --host 0.0.0.0 --port 5000
```

In the agent window:

```powershell
$env:MLFLOW_TRACKING_URI = "http://localhost:5000"
python -m llm.agent "How much does the Fiber 100 plan cost per month?"
python -m llm.agent "Estimate churn for a customer with 5 months tenure, monthly charges 89.9, month-to-month contract, fiber internet and 3 support calls."
```

Open `http://localhost:5000`, select the `lab6-agent` experiment, and inspect the retrieval, LLM and tool spans. Token counts depend on usage metadata returned by the model server. Save screenshots of the actual trace.

## 5. Golden-set evaluation and CI quality gate

The checked-in golden set has 22 questions, including 6 Arabic questions and examples for RAG, refusal and tool usage. Run unit tests:

```powershell
python -m pytest llm/tests tests -q
```

Run the full golden set against your live model and local churn API:

```powershell
python -m llm.eval.run_eval --threshold 0.7 --out reports/llm_eval.json
```

The evaluation computes exact-match rate and an LLM-as-judge score (scaled from 1–5 to 0–1). It exits with code 1 if either score is below the threshold. The CI workflow runs unit tests and evaluates the RAG/refusal subset using Qwen3-0.6B in an Ollama runner unless `LLM_BASE_URL` is configured as a repository secret. The local tool examples remain part of the golden set and are exercised when the Lab 5 API is running locally.

## 6. Guardrails

`llm/guardrails.py` blocks questions longer than 600 characters, detects common email/card/Jordanian phone/national-ID patterns, and refuses prompt-injection phrases in English and Arabic. The checks are intentionally simple and explainable for a lab demonstration; they are not a complete security product.

```powershell
python -m pytest llm/tests/test_guardrails.py -q
```

## 7. Token and latency dashboard

The gateway exposes Prometheus metrics at `http://localhost:8001/metrics`. The Lab 5 dashboard JSON now includes LLM generated tokens per second and p95 request latency panels. If your Lab 5 Minikube monitoring stack is available, apply the scrape configuration:

```powershell
helm upgrade monitoring prometheus-community/kube-prometheus-stack -n monitoring -f monitoring/values.yaml -f monitoring/values-llm.yaml --wait
```

The scrape target is `host.minikube.internal:8001`. Confirm it resolves from Minikube and generate a few LLM requests before expecting non-empty graphs.

## 8. Azure Container Apps deployment

The official deployment workflow is `.github/workflows/llm-deploy.yml`. It builds `llm/Dockerfile.vllm` (vLLM CPU + Qwen3-0.6B), pushes the image to GHCR, and deploys to Azure Container Apps with 2 vCPU, 4 GiB and minimum replicas 0. Authentication uses GitHub OIDC, not a stored password.

The repository needs these GitHub Actions secrets before the workflow can deploy:

- `AZURE_CLIENT_ID`
- `AZURE_TENANT_ID`
- `AZURE_SUBSCRIPTION_ID`

For a private GHCR package, also configure `GHCR_USERNAME` and `GHCR_READ_TOKEN` (a package read-only token) so the workflow can configure the Azure Container App registry on create/update. A public package needs neither GHCR secret. The workflow reapplies 2 vCPU, 4 GiB, scale-to-zero, and max replica settings on updates as well as first creation.

The Azure app registration must have a federated credential whose subject matches this GitHub repository and branch, and it needs permission to create/update the resource group and Container App resources. The workflow defaults to `westeurope`; change `LOCATION` to a region enabled for the subscription. After the first image push, ensure the GHCR package can be pulled by Azure (make it public or configure registry credentials). A successful workflow prints the public endpoint URL and runs the cloud benchmark. Do not claim deployment or paste an endpoint unless the workflow actually succeeds.

**Resource note:** vLLM CPU is memory-intensive. Although the handout specifies 2 vCPU / 4 GiB for Container Apps, the container may fail to start if the platform/runtime overhead leaves insufficient memory. If that happens, retain the failure log and ask the instructor before changing the required size/model.

## 9. Cost calculation

`COST.md` contains the cost formula, blank performance measurement cells, the observed service checks, and a separate illustrative cloud rate. Fill performance cells only after a real benchmark and use the current price for the selected Azure region. The deployment workflow's `$0.216/hour` is not a verified regional quote.

## Submission checklist

- GitHub repository link.
- Laptop vs Azure benchmark table (TTFT and tokens/s at concurrency 1 and 4) and cost per million tokens.
- Deployment workflow and public endpoint URL.
- MLflow trace screenshots showing retrieval, LLM and tool spans/token counts.
- Evaluation report and CI quality gate.
- Updated `COST.md`.
- One 5–8 minute MP4 video submitted to the AI381 MLOPs assignment on Microsoft Teams. Start with the e-learning profile page for Checkpoint 0, show your face and voice, say each checkpoint label aloud, and keep each result visible for at least five seconds. Use `StudentID_FirstName_LastName_Lab6.mp4` with your actual JUST details.

See `VIDEO_SCRIPT.md` for a short presentation outline. The handout says the code and video you submit must be your own; be ready to explain the implementation and trade-offs.

## Official references

- [vLLM documentation](https://docs.vllm.ai/)
- [Azure Container Apps documentation](https://learn.microsoft.com/en-us/azure/container-apps/)
- [Azure Container Apps GitHub Actions](https://learn.microsoft.com/en-us/azure/container-apps/github-actions)
- [Azure Container Apps registry CLI](https://learn.microsoft.com/en-us/cli/azure/containerapp/registry)
- [MLflow documentation](https://mlflow.org/docs/latest/)
- [Ollama](https://ollama.com/)
- [GitHub Actions documentation](https://docs.github.com/en/actions)
- [Docker documentation](https://docs.docker.com/)
- [Grafana documentation](https://grafana.com/docs/)

See `SUBMISSION_STATUS.md` for a precise list of repository deliverables and account- or machine-dependent evidence still required before the course submission.
