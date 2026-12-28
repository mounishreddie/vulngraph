# VulnGraph — Architecture Blueprint (Phase 0, Revised)

**VulnGraph** is a production-grade, multi-tenant **LangGraph investigation workflow, Hybrid RAG, Knowledge Graph, Contextual Risk Engine & MCP platform** for vulnerability triage, remediation workarounds, and security control mapping.

Built on **authoritative live public security sources** — never synthetic toy documents.

---

## 1. Multi-Source Data & Normalization Layer

Rather than connecting the LLM directly to external APIs, VulnGraph ingests and normalizes authoritative sources into PostgreSQL as the canonical source of truth:

| Source | Purpose |
| :--- | :--- |
| **OSV.dev** | Ecosystem & version-range vulnerability matching (PyPI, npm, Maven, etc.) |
| **NVD** | CVE records, CVSS scores, CPEs & affected-product metadata |
| **CISA KEV** | Confirmed known-exploited vulnerability signal |
| **FIRST EPSS** | Empirical probability of exploitation in the wild |
| **GitHub Advisory DB (GHSA)** | Package ecosystem advisories & affected/patched version ranges |
| **MITRE CWE** | Weakness classification & hierarchy |
| **NIST SP 800-53 (PDF)** | Security control reference framework (complex PDFs, tables, provenance) |

---

## 2. Two Logical Data Scopes (Shared vs. Tenant-Owned)

Never duplicate public vulnerability intelligence per tenant. Every store (PostgreSQL, Qdrant, Neo4j, S3) enforces two explicit scopes:

- **`shared` scope:** OSV, NVD, GHSA, CISA KEV, FIRST EPSS, MITRE CWE, and public NIST/advisory documentation.
- **`tenant` scope:** applications, dependency inventories, internal documents, scan results, audit logs, and business context.

Authorization checks determine which `tenant` context can be joined with `shared` intelligence.

---

## 3. LangGraph Investigation Workflow (Workflow > Unnecessary LLM Agents)

Instead of paying latency & token costs for 4 autonomous LLM agents on every request, the four investigation specialists start as **deterministic Python LangGraph nodes/tools**. LLM calls are reserved for **complex planning/routing**, **grounded synthesis**, and **policy/citation verification**.

```mermaid
flowchart TB
    Req["Incoming Request (Web UI / REST / MCP)"] --> Sec["6-Layer Security Boundary"]
    Sec --> Router["Supervisor / Intent Router (Rules + Fast LLM when ambiguous)"]

    subgraph Deterministic["Deterministic Python Nodes / Tools (Parallel)"]
        CVE["CVE Intelligence (Normalized Postgres + OSV/NVD/GHSA)"]
        RAG["Advisory Retrieval (Qdrant Dense + Sparse RRF)"]
        Graph["Graph Investigation (Bounded Parameterized Neo4j)"]
        Risk["Risk Prioritization (Stage A Engine; Stage B ML later)"]
    end

    Router --> CVE & RAG & Graph & Risk
    CVE & RAG & Graph & Risk --> Agg["Evidence Aggregation (AuthZ check + Dedup)"]
    Agg --> Synth["Grounded Answer Generation (Tiered LLM Router)"]
    Synth --> Verify["Citation & Policy Verification (Before Sending Answer!)"]
    Verify --> Cache["Exact Redis Cache (Scoped + AuthZ Re-verified) + Audit Log"]
    Cache --> Resp["Stream Verified Answer + Citations + Telemetry"]
```

**Streaming safety rule (no unverified advice):** Stream **progress events** while nodes run (`"Checking OSV..."`, `"Querying Neo4j..."`, `"Verifying citations..."`), generate the full draft answer internally, verify citations & policy constraints, **then** stream the verified answer to the client.

---

## 4. Defense-in-Depth Security (6 Explicit Layers)

Payload filtering in Qdrant alone is **never** the security boundary. Every request passes through:
1. **Authentication** (JWT / API key — anonymous read-only public demo has its own isolated tenant scope)
2. **Tenant Authorization** (server-derived `tenant_id` — client or LLM can **never** supply `tenant_id`)
3. **Document-Level Authorization** (role/classification checks against Postgres records)
4. **Backend-Generated Qdrant Filters** (mandatory pre-filter injected server-side: `scope='shared'` OR authorized `tenant_id`)
5. **Backend-Generated Neo4j Restrictions** (parameterized scope/tenant constraints + depth `1..3`)
6. **Pre-Response Citation Authorization Check** (verify every cited artifact is permitted before returning)

Isolation tests will explicitly verify boundaries across **PostgreSQL, Qdrant, Neo4j, Redis, and S3**.

---

## 5. Two-Stage Risk Prioritization Design

We will **not** fabricate ground-truth labels by combining input features.

- **Stage A — Deterministic Contextual Priority Engine (Build First)**
  - Transparent weighted/rule engine combining: KEV status, EPSS, CVSS, fix availability, dependency reachability, application exposure, and business criticality.
  - Outputs: priority score, risk tier, and exact contributing evidence.
- **Stage B — Supervised ML Model (Build Only With Defensible Target Label)**
  - Explicit target (not vague "will be exploited"): **probability that a vulnerability is added to the CISA KEV catalog within a defined future observation window**, using **only** information available at prediction time.
  - Store historical feature snapshots, enforce strict time-based cutoffs, and account for delayed/incomplete labels.
  - Compare against Stage A rule baseline: Logistic Regression → Random Forest → XGBoost/LightGBM + SHAP using **PR-AUC, Precision@K, Recall@K, F1, and Calibration**.
  - **If historical data is insufficient, retain Stage A** rather than manufacture a Stage B result.

---

## 6. Caching & Observability Decisions

- **Caching (Exact First, No Premature Semantic Cache):**
  - Composite key:
    `SHA256(tenant_id | auth_scope | auth_policy_version | normalized_query | data_version | model_version | prompt_version)`
  - **Cache-hit sequence (cache must NEVER bypass AuthZ):**
    1. Authenticate request → 2. Derive tenant & auth scope → 3. Check cache key → 4. **Revalidate authorization on cached evidence** → 5. Return only currently authorized citations.
  - Semantic caching is deferred until false-hit safety on security-sensitive questions is evaluated.
- **Observability (Single Primary Stack — No LangSmith Overlap):**
  - **OpenTelemetry:** standard traces, metrics, and context propagation.
  - **Langfuse:** LLM/workflow traces, prompts, token costs, scores, and evaluations.
  - **AWS CloudWatch:** infrastructure, container, and operational alerts.

---

## 6. Realistic Milestone Roadmap (~165–230 Hours Total)

| Milestone | Realistic Effort | Deliverable |
| :--- | :---: | :--- |
| **Milestone 1: Core v1** | **~70–90 hrs** | Phase 0 (Git/CI) → Multi-source ingestion & Postgres normalization → Chunking comparisons → Qdrant hybrid + refined Neo4j + ablation → LangGraph deterministic workflow → Stage A Risk Engine → Exact Redis cache |
| **Milestone 2: Secure Public Demo + Cloud** | **~45–60 hrs** | 6-layer AuthZ & 5-store isolation tests → Public rate-limited MCP server (HTTP + stdio) → OTel + Langfuse → Docker + AWS Terraform (`S3`, `SQS`, `ECR`, `ECS Fargate`, `Secrets Manager`, `CloudWatch`, Budgets) → Clean Demo UI |
| **Milestone 3: Hardening, K8s & ML** | **~50–80 hrs** | Golden dev/holdout dataset + DeepEval CI gate → Locust load testing → Local Kubernetes (`kind`/`helm`) → Stage B temporal ML model + SHAP (with verified target) → Semantic cache safety evaluation |

---

## 7. Target SLOs (Measured, Never Guessed)

| Metric | Target |
| :--- | :--- |
| **Cached Exact Query Latency (p95)** | `< 100ms` |
| **Simple Lookup TTFT (p95)** | `< 1.2s` |
| **Full Dependency Triage Latency (p95)** | `< 9.0s` |
| **Context Recall (holdout eval)** | `>= 0.85` |
| **Faithfulness (holdout eval)** | `>= 0.90` |
| **Citation ID Accuracy** | `>= 0.98` |
| **Cross-Tenant / AuthZ Leak Rate** | `0%` (across all 5 stores) |
