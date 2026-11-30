# Metric definitions

The evaluator uses deterministic, inspectable baselines. These metrics describe the supplied candidate answer and retrieval trace; they do not independently establish truth.

## Notation

- `D`: available document identifiers in the case.
- `C`: candidate citation identifiers.
- `E`: expected evidence identifiers.
- `R`: candidate ranked retrieval identifiers.
- `A`: candidate answer text.
- `T(x)`: lowercase alphanumeric content tokens after removing the small `STOP_WORDS` set in `app/evaluator.py`.

## Formulas and edge cases

| Metric | Formula | Empty / invalid input behavior |
|---|---|---|
| Citation validity | `|C ∩ D| / |C|` | `0.0` when `C` is empty. Duplicate available document IDs are rejected. |
| Evidence coverage | `|C ∩ E| / |E|` | `null` / N/A when `E` is empty. |
| Groundedness proxy | `|T(A) ∩ T(context(C ∩ D))| / |T(A)|` | `0.0` when the answer has no content tokens. Only validly cited documents contribute context. |
| Required-fact recall | count of required phrases found case-insensitively in `A` / number of required phrases | `null` / N/A when no facts are required. Matching is phrase containment, not semantic entailment. |
| Retrieval recall@k | `|set(R[:k]) ∩ E| / |E|` | `null` / N/A when `E` is empty. With no `k`, the entire ranking is used. `k` must be a positive integer. |
| Retrieval MRR | `1 / rank(first ID in R ∩ E)` | `null` / N/A when `E` is empty; `0.0` when no expected document appears in `R`. Ranking is one-indexed. |
| Latency | observed `candidate.latency_ms` | Compared directly with the maximum latency threshold; it is not normalized. |
| Estimated cost | observed `candidate.cost_usd` | Compared directly with the maximum cost threshold; it is not a provider billing statement. |

`retrieved_document_ids=[]` is an explicit empty ranking. Older cases that omit the field use `candidate.citations` as their backward-compatible ranking. This keeps citation quality and retrieval quality separate when a ranking is supplied.

## Threshold decisions

A case passes only when every defined quality metric meets its minimum threshold and both operational metrics are within their maximums. N/A metrics are excluded from failure checks and batch averages. Failed cases are marked for human review by the API/reporting layers.

Default thresholds are exposed by `GET /api/thresholds` and can be partially overridden per API request after Pydantic range validation.

## Interpretation

- Citation validity tests identifier existence, not citation entailment.
- Evidence coverage tests expected-document coverage, not whether every claim is supported.
- Groundedness measures lexical overlap, so paraphrases and contradictions can be misclassified.
- Required-fact recall is phrase matching, so it is intentionally easy to inspect and intentionally weaker than semantic grading.
- Recall@k and MRR measure retrieval placement separately from answer quality.
- Latency and cost are observed candidate fields; the harness does not call a model or estimate tokens.

See [`docs/CASE_STUDY.md`](CASE_STUDY.md) for the design rationale and [`docs/ARCHITECTURE.md`](ARCHITECTURE.md) for the data flow.
