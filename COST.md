# COST.md · AI381 Lab 6

All measured performance values must be filled from the student's own benchmark runs. They are intentionally left blank here rather than inventing measurements. Prices are estimates for teaching only; verify the current Azure region price before submission.

Azure Container Apps consumption billing uses allocated vCPU-seconds, GiB-seconds, and HTTP requests. The current documented monthly free grant is 180,000 vCPU-seconds, 360,000 GiB-seconds, and 2 million requests per subscription. The exact unit prices depend on region and offer; use the [Azure Container Apps pricing page](https://azure.microsoft.com/en-us/pricing/details/container-apps/) and [billing documentation](https://learn.microsoft.com/en-us/azure/container-apps/billing) for the actual subscription. The $0.216/hour value below is only the starter workflow's illustrative input, not a verified quote.

## Lab 3 and 4: Azure Container Apps (consumption plan, scale to zero)

| Item | Usage in a teaching week | Approximate cost |
|---|---|---:|
| churn-api, 0.5 vCPU / 1 GiB, about 5 active hours per week | about 9,000 vCPU-seconds and 18,000 GiB-seconds | inside the monthly free grant (subject to current offer) |
| Log Analytics, 30-day retention | under 0.5 GB per month | about $1 |
| Storage account for Terraform state | a few KB | under $0.10 |
| **Total per month** | | **about $1** |

## Lab 5: AKS comparison (estimate only; students do not create AKS)

| Item | Choice | Approximate monthly cost |
|---|---|---:|
| Control plane | AKS Free tier | $0 |
| Nodes | 2 × Standard_B2s, always on, 730 hours | about $60–70 |
| Managed disks | 2 × 32 GB Standard SSD | about $5 |
| Load balancer + public IP | Standard | about $20 |
| Monitoring | Managed Prometheus + Grafana, small | about $10–20 |
| **Total per month** | | **about $95–115** |

## Lab 6: LLM benchmark results

No Lab 6 performance measurements were captured. Docker Desktop and the API container worked, but the vLLM model endpoint did not become ready: its first weight download failed at Hugging Face Xet CAS, and the standard-HTTP retry did not reach readiness in this session. The requested laptop and Azure rows remain blank. See `reports/benchmark_status.json`. Run `python -m llm.benchmark` against the laptop gateway, then run it against the Azure Container Apps endpoint. Do not use the local 2-vCPU/4-GiB simulation as if it were Azure measurements.

### Other observed local costs and services

- The project's FastAPI image was built and its Docker container returned a real `POST /predict` result (`churn_probability: 0.827`) for the test input. This is functional evidence, not an LLM throughput measurement.
- The existing MLflow tracking server health endpoint returned HTTP 200. A traced agent tool request timed out, so no verified trace or token usage is included in cost calculations.
- The official Prometheus and Grafana image pulls timed out through the Docker network proxy. No monitoring service cost or dashboard result is claimed.

| Environment | Model | Concurrency | TTFT median (s) | TTFT worst (s) | Aggregate tokens/s | Cost/hour (USD) | Cost per 1M tokens (USD) |
|---|---|---:|---:|---:|---:|---:|---:|
| Laptop | [actual model] | 1 | [measure] | [measure] | [measure] | electricity only | approximately 0 |
| Laptop | [actual model] | 4 | [measure] | [measure] | [measure] | electricity only | approximately 0 |
| Azure Container Apps | Qwen/Qwen3-0.6B | 1 | [measure] | [measure] | [measure] | 0.216* | [calculate] |
| Azure Container Apps | Qwen/Qwen3-0.6B | 4 | [measure] | [measure] | [measure] | 0.216* | [calculate] |

`*` The starter workflow uses an illustrative $0.216/hour estimate for 2 vCPU and 4 GiB. Replace it with the actual price for the selected region and billing model.

### Formula

The benchmark script uses aggregate server throughput:

`cost per 1M generated tokens = hourly cost / (aggregate tokens per second × 3600) × 1,000,000`

For the illustrative $0.216/hour estimate:

`cost per 1M tokens = 0.216 / (measured tokens per second × 3600) × 1,000,000`

Scale-to-zero reduces idle compute charges, but the first request after inactivity can have a cold-start delay. The measured throughput and cold-start trade-off should be discussed in the reflection.

## What the comparison means

- A local laptop run has no direct cloud compute bill, but it uses local electricity and depends on available CPU/RAM.
- A 2-vCPU / 4-GiB cloud container is billed while active; scale-to-zero reduces idle compute cost.
- A small CPU model is slower than a GPU-backed hosted model, but it gives control over deployment and data flow.
- Use actual benchmark output and the current Azure pricing calculator for final numbers. Do not submit the placeholders above as measured results.
