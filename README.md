# AI Document Intelligence Evaluator

<div align="center">

[![CI](https://github.com/alianisreyesr/ai-document-intelligence-evaluator/actions/workflows/ci.yml/badge.svg)](https://github.com/alianisreyesr/ai-document-intelligence-evaluator/actions/workflows/ci.yml)
[![CodeQL](https://github.com/alianisreyesr/ai-document-intelligence-evaluator/actions/workflows/codeql.yml/badge.svg)](https://github.com/alianisreyesr/ai-document-intelligence-evaluator/actions/workflows/codeql.yml)
[![Release](https://img.shields.io/badge/Release-v0.1.0-2E7D32?style=flat-square)](https://github.com/alianisreyesr/ai-document-intelligence-evaluator/releases/tag/v0.1.0)
[![Live Demo](https://img.shields.io/badge/Live_Demo-GitHub_Pages-0284c7?style=flat-square&logo=githubpages&logoColor=white)](https://alianisreyesr.github.io/ai-document-intelligence-evaluator/)
[![Python](https://img.shields.io/badge/Python-3.11%20%7C%203.12-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-evaluation_API-009688?style=flat-square&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![Streamlit](https://img.shields.io/badge/Streamlit-dashboard-FF4B4B?style=flat-square&logo=streamlit&logoColor=white)](https://streamlit.io/)
[![License](https://img.shields.io/badge/License-MIT-2E7D32?style=flat-square)](LICENSE)

**RAG Evaluation · Groundedness · Citation Validity · Recall@k · Human-Review Routing**

*A provider-neutral evaluation harness for document-grounded AI answers — making answer quality measurable before a result is accepted.*

[**Live Demo**](https://alianisreyesr.github.io/ai-document-intelligence-evaluator/) · [Preview](#portfolio-preview) · [Quick start](#run-it-in-one-command) · [Architecture](#architecture-and-data-flow) · [Metrics](docs/METRICS.md)

</div>

> **Synthetic-data boundary:** every document, answer, and telemetry value in this repository is fictional. The scores are deterministic regression and triage signals; they do not prove factual correctness, safety, fairness, or production readiness.

## Portfolio preview

![Interactive AI Document Intelligence Evaluator preview showing quality gate thresholds, citations, and per-case metrics](docs/assets/ai-quality-dashboard.png)

Try the [**interactive GitHub Pages explorer**](https://alianisreyesr.github.io/ai-document-intelligence-evaluator/) to adjust quality-gate thresholds live or run the full FastAPI + Streamlit suite locally.

## Why this project

Fluent RAG answers can still cite missing documents, omit expected evidence, invent unsupported language, or exceed an operating budget. This project turns those risks into a repeatable software contract:

```text
synthetic golden case -> deterministic scoring core -> metric record
                                                   -> pass / human review
                                                   -> HTML, JSON, API, CLI, dashboard
```

The evaluator is deliberately provider-neutral. A model or retriever only needs to produce the candidate answer, citations/ranking, and observed latency/cost fields.

## Run it in one command

From a fresh clone:

```bash
docker compose up --build
```

Open the interactive dashboard at <http://localhost:8501> or the API evidence view at <http://localhost:8000>. The API also exposes `/docs` for the OpenAPI contract.

`make run` is an equivalent shortcut when GNU Make is available.

### Three-command quickstart

```bash
# 1. Build and start the API + Streamlit dashboard.
docker compose up --build

# 2. In another terminal, verify the API boundary.
curl http://localhost:8000/health

# 3. Run the bundled synthetic golden set through the same container image.
docker compose run --rm api python -m app.cli data/evaluation_cases.json
```

Expected CLI output is generated from the checked-in dataset:

```text
CASE-001 PASS citation_validity=1.00 coverage=1.00 groundedness=0.86 facts=1.00 latency_ms=420 cost_usd=0.0018
CASE-002 FAIL citation_validity=0.50 coverage=0.50 groundedness=0.64 facts=0.50 latency_ms=1280 cost_usd=0.0042
```

For local development, the equivalent commands are:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-dev.txt
.venv/bin/python -m pytest -q --cov=app --cov-fail-under=90
```

## Architecture and data flow

```mermaid
flowchart LR
  A["Synthetic golden cases"] --> B["Case loader"]
  B --> C["Deterministic scoring core"]
  D["Candidate answer + citations"] --> C
  E["Retrieved document ranking"] --> C
  F["Latency + cost telemetry"] --> C
  C --> G["Metric record"]
  G --> H{"Threshold decision"}
  H -->|pass| I["Accepted for downstream review"]
  H -->|fail| J["Human-review queue + diagnostics"]
  G --> K["FastAPI"]
  G --> L["CLI + HTML/JSON report"]
  G --> M["Streamlit dashboard"]
```

The scoring function in `app/evaluator.py` is the single source of truth. The API, CLI, batch report, and dashboard call it rather than maintaining separate metric implementations. The API keeps only bounded, process-local history for reproducible demos; it is not a production persistence layer.

## Metrics

Let `D` be available document IDs, `C` cited IDs, `E` expected evidence IDs, `R` the ranked retrieved IDs, `A` the answer, and `T(x)` normalized content tokens.

| Metric | Formula / interpretation | Pass rule |
|---|---|---|
| Citation validity | `|C ∩ D| / |C|` (`0` when no citations are supplied) | `>=` threshold |
| Evidence coverage | `|C ∩ E| / |E|` | `>=` threshold; N/A when `E` is empty |
| Groundedness proxy | `|T(A) ∩ T(context(C ∩ D))| / |T(A)|` | `>=` threshold |
| Required-fact recall | required phrases found in `A` / required phrases | `>=` threshold; N/A when no facts are required |
| Retrieval recall@k | `|R[:k] ∩ E| / |E|`; whole `R` when `k` is omitted | `>=` threshold; N/A when `E` is empty |
| Retrieval MRR | `1 / rank(first ID in R ∩ E)`; `0` when no expected ID is retrieved | `>=` threshold; N/A when `E` is empty |
| Latency | observed candidate latency in milliseconds | `<=` threshold |
| Estimated cost | observed candidate cost in USD | `<=` threshold |

Token metrics lowercase alphanumeric terms and remove a small documented stop-word set. N/A metrics are returned as `null`, excluded from averages, and do not create threshold failures. Full definitions and edge-case behavior live in [`docs/METRICS.md`](docs/METRICS.md).

## Inspect the outputs

- **FastAPI:** `GET /health`, `POST /api/evaluations`, `GET /api/thresholds`, `GET /api/evaluations/history`, and `GET /api/experiments/compare`. Evaluation responses include `decision` (`pass` or `human_review`) and `review_required` alongside the metric failures.
- **CLI:** `python -m app.cli data/evaluation_cases.json` prints one deterministic line per case.
- **Reproducible report:** `python -m app.report --input data/evaluation_cases.json --output reports/evaluation-dashboard.html` writes self-contained HTML plus JSON.
- **Inspectable snapshot:** [`docs/evaluation-report.json`](docs/evaluation-report.json) is a checked-in report generated from the bundled dataset.
- **Dashboard:** the Streamlit app filters the golden-set review queue, compares quality dimensions, and shows failure frequencies. See the [Portfolio preview](#portfolio-preview) above or explore the [live interactive demo](https://alianisreyesr.github.io/ai-document-intelligence-evaluator/).

## Quality gates

```bash
.venv/bin/ruff check .
.venv/bin/mypy
.venv/bin/python -m pytest -q --cov=app --cov-report=term-missing --cov-fail-under=90
docker build -t ai-document-intelligence-evaluator:local .
```

GitHub Actions runs Ruff, mypy, the Python 3.11/3.12 test matrix with a 90% coverage gate, dependency auditing, secret scanning, CodeQL, and the container build. Dependencies are intentionally small: FastAPI/Uvicorn for the service, Streamlit/Pandas for the dashboard, and pytest/Ruff/mypy for development.

## Repository map

| Path | Purpose |
|---|---|
| `app/evaluator.py` | Metric definitions, thresholds, and per-case scoring |
| `app/main.py` | FastAPI contracts, evaluation endpoint, history, and comparison API |
| `app/report.py` | Batch aggregation and self-contained HTML/JSON report |
| `app/cli.py` | Minimal terminal runner |
| `dashboard.py` | Streamlit review dashboard |
| `data/evaluation_cases.json` | Small synthetic golden set with passing and failing cases |
| `tests/` | Metric, API, report, CLI, and dashboard regression tests |
| `docs/` | Architecture, formulas, case study, audit notes, and screenshot |

## Limitations and next steps

Lexical overlap is a transparent baseline, not semantic entailment. It can miss valid paraphrases and cannot reliably detect contradictions. A production evaluation program should add calibrated model-based graders, adversarial and multilingual cases, expert-reviewed labels, retrieval diversity, privacy controls, subgroup analysis, authentication, durable storage, monitoring, and sampled human review.

The next engineering extension is a provider adapter that converts real model/retriever traces into this contract without changing the scoring core.

## Portfolio context

This project is intentionally self-contained and synthetic. It demonstrates evaluation design, metric contracts, API boundaries, reproducible reporting, containerization, testing, and operational trade-off visibility without requiring a model provider or private documents.

## Portfolio Ecosystem

Related portfolio projects (synthetic data only):

| Project | Domain Focus | Status |
|---|---|---|
| **[Quality Deviation Risk Monitor](https://github.com/alianisreyesr/quality-deviation-risk-monitor)** | Deviation prioritization & explainable risk scoring | ✅ Active |
| **[GxP Change Control](https://github.com/alianisreyesr/gxp-change-control)** | Controlled change lifecycle & approvals | ✅ Active |
| **[AI Security Analyst](https://github.com/alianisreyesr/ai-security-analyst)** | Deterministic log detection, MITRE ATT&CK mapping, bounded AI summaries | ✅ Active |
| **[CSV Evidence Tracker](https://github.com/alianisreyesr/csv-evidence-tracker)** | Requirements traceability, IQ/OQ/PQ test execution, audit trail | ✅ Active |
| **[Data Integrity Case File](https://github.com/alianisreyesr/data-integrity-case-file)** | ALCOA+ investigation, CAPA readiness, local AI triage | ✅ Active |
| **[CSA Assurance Planner](https://github.com/alianisreyesr/csa-assurance-planner)** | Risk-based software assurance planning, FDA CSA alignment | ✅ Active |
| **[GxP Batch Data Pipeline](https://github.com/alianisreyesr/gxp-batch-data-pipeline)** | Batch manufacturing pipeline — DuckDB · dbt · quality gates | ✅ Active |
| **[Retail Operations Data Platform](https://github.com/alianisreyesr/retail-operations-data-platform)** | DuckDB analytics pipeline with tested quality gates | ✅ Active |
| **[Service Operations Command Center](https://github.com/alianisreyesr/service-operations-command-center)** | Incident intake, SLA targets, audit trail & Streamlit UI | ✅ Active |

---

Built by [Alianis Reyes Reyes](https://www.linkedin.com/in/alianis-reyes-reyes/).
