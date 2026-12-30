# VulnGraph — 84-Day Build & Learning Schedule

**Pace:** ~2.5 hrs/day, 6 days/week (15 hrs/week, 1 buffer/rest day per week) = **~210 hours (~14 weeks total)**.
*(At 5 hrs/day, this compresses to ~7 weeks.)*

### Daily 2.5-Hour Routine
- **0:00–0:30** — Learn the concept & compare options (trade-offs)
- **0:30–2:00** — Code & run commands yourself
- **2:00–2:20** — Write a test or measure a metric
- **2:20–2:30** — Clean Git commit (PR + CI when a feature finishes)

---

## Milestone 1 — Core v1 Working Locally (Days 1–34 · ~85 hrs)

### Week 1: Foundations, Git, CI & First API
- [x] **Day 1:** Architecture v1.0, schemas, `git init`, `.gitignore`, Commit #1 (`0e82b7f`)
- [x] **Day 2:** `feat/project-setup`, `pyproject.toml`, `uv venv`, `config.py`, `logging.py`, FastAPI `/health/live` & `/health/ready`
- [x] **Day 3:** First `pytest` tests, `ruff`/`mypy` checks, push to GitHub, add `.github/workflows/ci.yml`
- [x] **Day 4:** Open first Pull Request, watch CI run green (intentionally break & fix one lint error!), merge to `main`
- [ ] **Day 5:** Set up PostgreSQL (Neon free or local Docker) + Alembic migrations concept
- [ ] **Day 6:** Create core tables (`data_versions`, `vulnerabilities`, `vulnerability_aliases`, `source_observations`, `package_affected_ranges`)

### Week 2: Authoritative Data Ingestion & Python Performance
- [ ] **Day 7:** Generators (`yield`), `__slots__`, `tracemalloc` — streaming parser & memory benchmark
- [ ] **Day 8:** OSV.dev connector + raw JSON snapshot (S3-style layout) + normalize aliases
- [ ] **Day 9:** NVD connector + rate-limit backoff + retry decorator (`@retry`) + `source_observations`
- [ ] **Day 10:** CISA KEV & FIRST EPSS connectors + GHSA overlap deduplication
- [ ] **Day 11:** MITRE CWE loader + ecosystem-aware version comparators (PEP 440, SemVer, Maven)
- [ ] **Day 12:** Ingestion tests + GitHub PR + CI green

### Week 3: Complex PDFs & All 5 Chunking Strategies
- [ ] **Day 13:** PDF parsing (PyMuPDF vs Docling vs OCR fallback + tables & diagrams); download NIST SP 800-53 & advisories
- [ ] **Day 14:** `asyncio` vs threads vs `multiprocessing` (GIL demo) on batch PDF/API processing
- [ ] **Day 15:** Fixed-size & Recursive chunkers + SHA-256 content-hash dedup
- [ ] **Day 16:** Structural (heading/table-aware) & Parent-Child chunkers
- [ ] **Day 17:** Semantic chunker + 5-way chunking comparison benchmark
- [ ] **Day 18:** Pick winning strategy (write an ADR!), PR + merge

### Week 4: Qdrant Hybrid Search & Reranking
- [ ] **Day 19:** Docker basics (image vs container, ports, volumes, `docker-compose`) & launch Qdrant locally
- [ ] **Day 20:** Dense vs sparse (BM25) embeddings, HNSW, cosine, quantization; create `vulngraph_chunks_v1` + alias `vulngraph_chunks_active`
- [ ] **Day 21:** Index NIST/advisory chunks (`data_scope="shared"`, `cve_ids`, `cwe_ids`, `page`, `section_path`)
- [ ] **Day 22:** Dense-only vs sparse-only vs Hybrid RRF search endpoints
- [ ] **Day 23:** Cross-Encoder Reranker + precision/latency measurement
- [ ] **Day 24:** Retrieval ablation table + blue-green alias swap demo (`_v1` → `_v2` → rollback) + PR

### Week 5: Neo4j Knowledge Graph
- [ ] **Day 25:** Launch Neo4j (AuraDB Free or Docker) + Cypher basics & constraints/indexes
- [ ] **Day 26:** Load shared nodes (`Package`, `PackageVersion`, `Vulnerability`, `ExploitSignal`, `Weakness`, `Mitigation`, `Control`, `Document`)
- [ ] **Day 27:** Load relationships with provenance (`mapping_type: explicit|inferred`, `source`, `confidence`)
- [ ] **Day 28:** Parameterized, depth-bounded (`1..3`) graph queries (Cypher injection prevention)
- [ ] **Day 29:** Combine Postgres + Qdrant + Neo4j evidence; add to ablation study
- [ ] **Day 30:** Graph integration tests + PR + merge

### Week 6: LangGraph Workflow, Stage A Risk & Exact Cache
- [ ] **Day 31:** Stage A Deterministic Risk Engine (KEV gate, EPSS, CVSS, fix, reachability, exposure, criticality)
- [ ] **Day 32:** Workflow vs autonomous agents + LangGraph deterministic parallel nodes + intent router
- [ ] **Day 33:** Grounded synthesis, `temperature`/`top_p`/`top_k` experiment, verify citations before streaming verified answer
- [ ] **Day 34:** Exact Redis cache (strict composite key w/ `auth_policy_version` + re-auth check) + tag **`v1.0.0`**

---

## Milestone 2 — Security, Public MCP, AWS & Demo UI (Days 35–58 · ~60 hrs)

### Week 7: 6-Layer Security & Isolation Testing
- [ ] **Day 35:** AuthN vs AuthZ, JWT, server-derived `tenant_id`, RBAC
- [ ] **Day 36:** Tenant/app inventory endpoints (`shared` + `tenant` data scopes)
- [ ] **Day 37:** Backend-generated Qdrant filters, Neo4j restrictions, doc-level AuthZ & citation re-check
- [ ] **Day 38:** Indirect prompt-injection defense + PII redaction + input caps
- [ ] **Day 39:** Per-IP Redis rate limiter + daily token budget breaker + audit log writer
- [ ] **Day 40:** Cross-tenant isolation tests across Postgres, Qdrant, Neo4j, Redis & S3-prefix + PR

### Week 8: Public MCP Server
- [ ] **Day 41:** MCP protocol (tools, resources, stdio vs Streamable HTTP, typed schemas)
- [ ] **Day 42:** Typed MCP tools: `scan_dependencies`, `get_cve_details`, `score_risk`
- [ ] **Day 43:** Typed MCP tools: `search_advisories`, `trace_mitigation_graph`
- [ ] **Day 44:** Connect VulnGraph MCP live inside Cursor / Claude Desktop
- [ ] **Day 45:** MCP contract tests + rate-limit tests + docs
- [ ] **Day 46:** PR + CI green + merge

### Week 9: Observability & Reliability
- [ ] **Day 47:** OpenTelemetry (traces, spans, metrics, context propagation) & Langfuse
- [ ] **Day 48:** Instrument FastAPI + LangGraph + Postgres + Qdrant + Neo4j + LLM spans
- [ ] **Day 49:** Connect Langfuse Cloud Free + prompt versions & trace scores
- [ ] **Day 50:** Retries + exponential backoff + jitter, circuit breaker, Groq → Gemini fallback
- [ ] **Day 51:** Online monitoring signals (citation failure, low-similarity, refusal, feedback endpoint)
- [ ] **Day 52:** PR + outage failover smoke test

### Week 10: Docker, AWS (Terraform) & Public Demo UI
- [ ] **Day 53:** Multi-stage non-root `Dockerfile`, `.dockerignore`, local container run & image audit
- [ ] **Day 54:** AWS fundamentals (Free Plan, Budget Alert, IAM, S3, SQS+DLQ, ECR, ECS Fargate, Secrets Manager, CloudWatch)
- [ ] **Day 55:** Terraform modules — `plan` / `apply` / `destroy`
- [ ] **Day 56:** GitHub Actions CD (build → ECR → ECS → rollback) + scheduled daily ingestion cron
- [ ] **Day 57:** Clean minimal Public Demo UI (paste `requirements.txt`, progress stream, citations, graph, risk breakdown, telemetry bar)
- [ ] **Day 58:** Deploy publicly + verify live URL & MCP URL + tag **`v2.0.0`**

---

## Milestone 3 — Evals, Load Test, K8s & Stage B ML (Days 59–84 · ~65 hrs)

### Week 11: Golden Evals & Testing Pyramid
- [ ] **Day 59:** 100–150 query golden dataset (dev vs holdout split)
- [ ] **Day 60:** DeepEval (`Faithfulness`, `Answer Relevancy`, `Context Precision`, `Context Recall`) + judge pitfalls
- [ ] **Day 61:** Deterministic citation accuracy, refusal rate & prompt-injection red-team suite
- [ ] **Day 62:** `testcontainers` integration tests (real Qdrant + Postgres + Neo4j)
- [ ] **Day 63:** Eval regression gate in GitHub Actions CI + rollback trigger
- [ ] **Day 64:** PR + verify failing eval blocks merge

### Week 12: Load Testing & Scale Concepts
- [ ] **Day 65:** Locust load test (cached vs uncached vs dependency scan mixes)
- [ ] **Day 66:** Capture p50/p95/p99 latency, TTFT, RPS, error rate & 429 behavior
- [ ] **Day 67:** Optimize top bottleneck & re-measure
- [ ] **Day 68:** Semantic caching safety experiment
- [ ] **Day 69:** Study & document self-hosted LLM scale (`vLLM`, KV cache, PagedAttention, continuous batching, quantization)
- [ ] **Day 70:** Load-test report + PR

### Week 13: Kubernetes Track (Local `kind` + Helm, \$0)
- [ ] **Day 71:** Install `kind`, `kubectl`, `helm`; Pods, Deployments, ReplicaSets, Services
- [ ] **Day 72:** VulnGraph Helm chart (`Deployment`, `Service`, `ConfigMap`, `Secret`, probes)
- [ ] **Day 73:** Deploy to local `kind` + rolling update & `helm rollback`
- [ ] **Day 74:** HPA autoscaling, resource requests/limits & Ingress
- [ ] **Day 75:** Test pod kill, readiness fail & graceful `SIGTERM` drain
- [ ] **Day 76:** K8s README notes + PR

### Week 14: Stage B Temporal ML + Final Resume Polish
- [ ] **Day 77:** Audit historical snapshot data for explicit target (future KEV catalog addition window)
- [ ] **Day 78:** Chronological train/val/test split + Stage A baseline vs Logistic Regression
- [ ] **Day 79:** Random Forest vs XGBoost/LightGBM (PU/delayed labels & overfitting curves)
- [ ] **Day 80:** PR-AUC, Precision@K, Recall@K, F1, Calibration + SHAP *(keep Stage A if Stage B doesn't beat it!)*
- [ ] **Day 81:** Optional AWS Bedrock adapter smoke-test (IAM role, zero API keys)
- [ ] **Day 82:** Final README (diagram, real benchmarks, live URL, MCP snippet, ADRs)
- [ ] **Day 83:** Measured resume bullets + full mock interview drill
- [ ] **Day 84:** 2-min demo video + LinkedIn post + tag **`v3.0.0`**
