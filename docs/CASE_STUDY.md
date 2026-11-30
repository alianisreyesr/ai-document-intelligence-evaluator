# Case study: evaluating document-grounded AI answers

## Problem

Fluent answers can contain invalid citations, omit expected evidence, introduce unsupported language, or exceed latency and cost targets. A chatbot screenshot does not expose those risks.

## Evaluation response

Each synthetic golden case contains available documents, expected evidence identifiers, required facts, a candidate answer, citations/ranking, and observed operational telemetry. The same deterministic scorer is exercised by the API, CLI, report generator, Streamlit dashboard, and regression tests.

## Design decisions

- Start with deterministic, explainable metrics before introducing model-based graders.
- Separate citation existence, expected-evidence coverage, and retrieval placement.
- Ground the lexical baseline only in validly cited context.
- Treat empty expected sets as N/A rather than vacuous perfect scores.
- Evaluate latency and cost alongside answer-quality metrics.
- Emit an explicit pass/review decision and preserve failure names for diagnosis.
- Keep provider/model/prompt/retriever metadata at the API boundary without coupling the scorer to a vendor.

## Reproduction

```bash
docker compose up --build
docker compose run --rm api python -m app.report --input data/evaluation_cases.json --output reports/evaluation-dashboard.html
```

The bundled dataset intentionally produces one passing and one failing case. The CLI and generated report show the resulting 50% pass rate, 0.75 average citation validity, 0.75 average groundedness, 850 ms average latency, and $0.0030 average cost. These values are outputs of the checked-in deterministic code and dataset, not claims about a real model.

The JSON snapshot at [`docs/evaluation-report.json`](evaluation-report.json) is committed for inspection and can be regenerated with the report command above.

## Limitations

Lexical groundedness cannot detect every contradiction or valid paraphrase. Production evaluation would add calibrated semantic graders, diverse expert-reviewed datasets, adversarial and multilingual cases, retrieval diversity, subgroup analysis, privacy controls, authentication, durable history, monitoring, and sampled human review.
