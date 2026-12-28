# Interview Coverage Matrix — VulnGraph

## Round 1: Python, DSA & Machine Learning

| # | Question | Hands-On Artifact |
| :-: | :--- | :--- |
| 1 | Millions of records / low memory | `src/vulngraph/ingestion/` — NVD/OSV/EPSS streaming generators (`yield`), `__slots__`, `tracemalloc` benchmark |
| 2 | Decorators, generators, multiprocessing, multithreading | Retry/OTel/RBAC decorators, SSE & ingestion generators, `asyncio`/threads (I/O API calls), `ProcessPoolExecutor` (PDF/OCR CPU work) |
| 3 | Imbalanced / noisy labels in production | `src/vulngraph/ml/` — Stage A deterministic engine first; Stage B PU-aware supervised ML only with defensible chronological target label (no circular KEV leakage!) |
| 4 | Evaluation metrics for asymmetric FP vs FN | PR-AUC, Precision@K, Recall@K, F1, Calibration + RAG guardrail false-block vs leak matrix |
| 5 | Identifying & resolving overfitting | Chronological (temporal) split, Rule vs LogReg vs RF vs XGBoost/LightGBM learning curves, SHAP + dev/holdout eval split |

## Round 2: GenAI, RAG & LLMs

| # | Question | Hands-On Artifact |
| :-: | :--- | :--- |
| 1 | End-to-end RAG + optimize every layer | Chunking comparison (Phase 1) + Vector/Hybrid/Graph/Reranker ablation (Phase 2) |
| 2 | Complex PDFs (tables, images, scanned, multi-layout) | NIST SP 800-53 & vendor advisories via PyMuPDF vs Docling + OCR fallback + table preservation |
| 3 | FastAPI, Docker, Kubernetes & cloud | `infra/docker/`, `infra/terraform/` (AWS ECS Fargate, S3, SQS, ECR, IAM), `infra/k8s/` (Helm on local `kind`) |
| 4 | CI/CD, model versioning, monitoring & rollback | `.github/workflows/`, prompt/model versioning, Qdrant alias blue-green swap & rollback |
| 5 | Faithfulness, answer relevancy, context precision/recall | `src/vulngraph/evals/` — DeepEval + deterministic citation checks + CI gate |
| 6 | Multi-agent systems & LangGraph | `src/vulngraph/agents/` — workflow-first LangGraph (deterministic Python nodes + targeted LLM routing/synthesis/verification, Postgres checkpoints) |
| 7 | Monitoring hallucinations, retrieval failures, model perf | OpenTelemetry + Langfuse + online eval sampling + low-similarity/refusal alerts |
| 8 | Temperature, Top-K, Top-P | Phase 3 parameter sweep measuring determinism, JSON validity & faithfulness |
| 9 | Latency & cost at thousands of concurrent users | Tiered routing, exact scoped Redis cache first (semantic cache later), rate limits, Locust load test + vLLM/KV-cache/PagedAttention study |
