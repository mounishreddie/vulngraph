# Data & Storage Schemas (Phase 0, Frozen v1.0)

Every piece of runtime state lives **outside** ephemeral app containers across two explicit scopes:
- **`shared`:** public security intelligence (`OSV`, `NVD`, `GHSA`, `KEV`, `EPSS`, `CWE`, public `NIST`/advisories) — stored **once**, never duplicated per tenant.
- **`tenant`:** applications, dependency inventories, internal documents, scan results, audit logs, and business context.

**S3 layout reflects scope:** `s3://<bucket>/shared/<source>/<date>/...` vs `s3://<bucket>/tenants/<tenant_id>/...`.

---

## 1. PostgreSQL Tables (Canonical Source of Truth + Provenance)

### Shared Security Intelligence & Provenance
1. **`data_versions`** — ingestion snapshot identifiers (`data_version`, `source`, `started_at`, `completed_at`, `record_count`, `status`) used by retrieval, caching, evals, and rollback.
2. **`vulnerabilities`** — canonical merged record (`vuln_id`, `cvss_score`, `cvss_vector`, `epss_score`, `epss_percentile`, `in_kev`, `kev_date_added`, `exploit_maturity`, `published_at`, `modified_at`, `data_version`).
3. **`vulnerability_aliases`** — maps `CVE`, `GHSA`, `OSV`, `PYSEC`, etc. → canonical `vuln_id` (`alias_id`, `alias_scheme`, `vuln_id`, `source`).
4. **`source_observations`** — preserves individual raw observations per source (handles conflicts, history & replay):
   `observation_id`, `vuln_id`, `source`, `source_record_id`, `raw_record_hash`, `raw_s3_uri`, `observed_at`, `source_modified_at`, `data_version`.
5. **`package_affected_ranges`** — ecosystem-aware version ranges **plus raw source JSON**:
   `id`, `vuln_id`, `advisory_id`, `source`, `ecosystem` (`PyPI|npm|Maven|Go|...`), `package_name`, `range_type` (`ECOSYSTEM|SEMVER|GIT`), `introduced_version`, `fixed_version`, `last_affected_version`, `raw_ranges_json` (`JSONB` — faithful OSV/GHSA event preservation!).
   > **Hard rule:** NEVER compare versions as plain strings. Use ecosystem-specific comparators (`packaging.version` for PEP 440, SemVer for npm, Maven comparator for Java).
6. **`package_versions`** — observed concrete versions linked to verified matches.
7. **`control_mappings`** — `cwe_id`, `control_id`, `framework`, `mapping_type` (`explicit|inferred`), `source`, `confidence`, `provenance_note`.
8. **`historical_feature_snapshots`** *(for Stage B temporal ML evaluation)* — point-in-time feature rows captured at `as_of_date` with strict cutoff enforcement.

### Tenant-Owned & Operational Data
9. **`applications`** — `tenant_id`, `app_id`, `name`, `exposure`, `business_criticality`.
10. **`documents`** — `doc_id`, `data_scope` (`shared|tenant`), `tenant_id` (nullable iff `shared`), `doc_type`, `source`, `version`, `s3_uri`, `sha256_hash`, `access_roles`, `status`.
11. **`ingestion_jobs`** — `job_id`, `source`, `data_version`, `status`, `attempt`, `records_processed`, `error_message`, `duration_ms`.
12. **`audit_logs`** — `trace_id`, `tenant_id`, `auth_scope`, `auth_policy_version`, `endpoint`, `query_hash`, `data_version`, `model_used`, `prompt_version`, `cache_hit`, `ttft_ms`, `total_ms`, `tokens_in`, `tokens_out`, `cost_usd`, `refused`.
13. **`user_feedback`** & **`checkpoints`** (LangGraph `PostgresSaver`).

---

## 2. Qdrant Collection Schema (`vulngraph_chunks_v1`)

Accessed exclusively via alias **`vulngraph_chunks_active`** (blue-green swaps & instant rollback).

- **Named Vectors:** `dense` (`Cosine`, configurable dim, optional `int8` quantization) + `sparse` (BM25 / lexical weights for exact IDs like `CVE-2024-3094`, `CWE-502`, `SI-2`).
- **Fusion:** Server-side **RRF**.
- **Indexed Payload Fields (backend-injected pre-filters — never sole security boundary!):**
  `data_scope` (`shared|tenant`), `tenant_id` (null when `shared`), `access_roles`, `doc_id`, `doc_type`, `cve_ids`, `cwe_ids`, `ecosystem`, `status`, `data_version`, `page`, `section_path`, `parent_id`, `content_hash`, `published_date`, `text`.

---

## 3. Neo4j Knowledge Graph Schema (Refined & Provenance-Aware)

Built strictly from verified normalized PostgreSQL records. All Cypher is **parameterized**, scope/tenant-restricted, and depth-bounded (`1..3`).

### Shared Nodes (`data_scope: "shared"`)
- `(:Package {ecosystem, name})`
- `(:PackageVersion {ecosystem, name, version})`
- `(:Vulnerability {cve_id, severity, cvss_score, epss_score, published_date})`
- `(:ExploitSignal {signal_id, source, signal_type, observed_at, url})`
- `(:Weakness {cwe_id, name, category})`
- `(:Mitigation {mitigation_id, kind, description, workaround_only})`
- `(:Control {control_id, framework, family, title})`
- `(:Document {data_scope: "shared", doc_id, source, doc_type, version, status, published_date})`

### Tenant Nodes (`data_scope: "tenant"`, `tenant_id`)
- `(:Application {data_scope: "tenant", tenant_id, app_id, name, exposure, business_criticality})`
- `(:Document {data_scope: "tenant", tenant_id, doc_id, source, doc_type, version, status, published_date})`

### Relationships (with Provenance)
- `(:Application)-[:USES {reachability: "reachable"|"unreachable"|"unknown"}]->(:PackageVersion)`
- `(:PackageVersion)-[:INSTANCE_OF]->(:Package)`
- `(:PackageVersion)-[:AFFECTED_BY {range_id, source, advisory_id, verified_in_pg: true}]->(:Vulnerability)`
- `(:Vulnerability)-[:HAS_SIGNAL]->(:ExploitSignal)`
- `(:Vulnerability)-[:CLASSIFIED_AS {source}]->(:Weakness)`
- `(:Vulnerability)-[:ADDRESSED_BY {mapping_type: "explicit"|"inferred", source}]->(:Mitigation)`
- `(:Weakness)-[:MITIGATED_BY {mapping_type: "explicit"|"inferred", source, confidence}]->(:Control)`
- `(:Document)-[:DESCRIBES]->(:Vulnerability|:Mitigation|:Control)`
- `(:Control)-[:SUPERSEDES]->(:Control)`
- `(:Document)-[:SUPERSEDES]->(:Document)`

---

## 4. Redis Exact-Cache Key Format (Phase 7)

```text
vg:cache:{sha256(tenant_id | auth_scope | auth_policy_version | normalized_query | data_version | model_version | prompt_version)}
```

On every cache hit: **authenticate → derive scope → lookup → revalidate AuthZ on cached evidence → return only authorized citations**.
