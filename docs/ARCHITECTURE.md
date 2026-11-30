# Architecture

The repository is a small, provider-neutral evaluation system with one scoring core and several delivery surfaces.

```mermaid
flowchart LR
  A["Synthetic cases"] --> B["JSON loader"]
  B --> C["app.evaluator.score_case"]
  D["API candidate request"] --> C
  E["CLI / report case"] --> C
  C --> F["Metric record"]
  F --> G["Threshold decision"]
  G -->|pass| H["Review-ready result"]
  G -->|fail| I["Human-review queue"]
  F --> J["FastAPI response + bounded history"]
  F --> K["HTML / JSON report"]
  F --> L["Streamlit dashboard"]
```

## Runtime boundaries

- `app/evaluator.py` owns formulas, threshold defaults, N/A behavior, and per-case decisions.
- `app/main.py` validates API input, applies optional threshold overrides, adds evaluation metadata, and stores only a bounded process-local history for demos.
- `app/report.py` aggregates the same per-case records and renders a self-contained HTML report plus JSON evidence.
- `app/cli.py` is a thin terminal adapter over `score_case`.
- `dashboard.py` reads the batch report and provides filters/visual review; it does not implement a second scoring path.
- `data/evaluation_cases.json` is synthetic and contains both passing and intentionally failing examples.

## Evaluation flow

```mermaid
sequenceDiagram
  participant User
  participant Surface as API / CLI / report / dashboard
  participant Evaluator
  participant Dataset as Synthetic JSON
  User->>Surface: Provide or load candidate case
  Surface->>Evaluator: Validate and score
  Evaluator->>Dataset: Read available document text (batch/demo path)
  Evaluator-->>Surface: Metrics, failures, decision
  Surface-->>User: Evidence, diagnostics, and review routing
```

## Deployment

`Dockerfile` builds a non-root Python 3.11 image with a healthcheck. `docker-compose.yml` starts the API on port 8000 and Streamlit on port 8501. Both services use the same image and the dashboard waits for the API healthcheck.

The demo intentionally has no model provider, external vector database, authentication, or durable storage. This makes local and CI runs deterministic and keeps the synthetic-data boundary explicit.

## Production evolution

```mermaid
flowchart LR
  A["Provider / retriever adapters"] --> B["Versioned trace contract"]
  B --> C["Expanded golden + adversarial sets"]
  C --> D["Deterministic + calibrated semantic graders"]
  D --> E["Experiment comparison"]
  E --> F["Human review workflow"]
  G["Privacy, safety, monitoring, auth"] -. governs .-> B
  G -. governs .-> D
  G -. governs .-> F
```
