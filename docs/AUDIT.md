# Portfolio-readiness audit

Audit date: 2026-11-30  \
Repository: `alianisreyesr/ai-document-intelligence-evaluator`  \
Baseline: `main` at `36fabc23edb2e91bca75597104531793a20ef4f7`

## Scope and evidence

The audit covered the repository tree, README, Python/runtime and development dependencies, tests, Dockerfile, Compose file, `.gitignore`, all GitHub Actions workflows, application/data flow, metric implementations and formulas, the synthetic dataset, and the GitHub open-issue queue. The codebase knowledge graph reported 290 nodes and 735 edges with complete parse coverage for the relevant source paths. GitHub search returned no open issues, so there was no issue backlog to classify or close.

Baseline checks run locally:

- 41 tests passed with 99.11% application coverage.
- Ruff and mypy passed.
- The CLI produced two deterministic case lines and the report generator produced a 50% pass-rate report.
- `docker compose config` and a Docker image build passed.
- Secret/local-path scanning found no credentials, personal documents, or real data; the dataset and screenshot are synthetic.

## Findings

| Severity | Finding | Effort | Planned treatment |
|---|---|---:|---|
| High | The implementation was strong but direct formula tests did not explicitly assert every metric, especially latency, cost, MRR edge cases, and the groundedness denominator. | M | Add metric-contract tests and preserve a single scorer. |
| Medium | MRR returned `0.0` for an empty expected set while other retrieval metrics were N/A; an explicitly empty retrieval list also fell back to citations because of truthiness-based selection. | S | Make N/A semantics and empty-ranking behavior explicit, with regressions. |
| Medium | README onboarding was longer than the requested two-minute path and did not clearly foreground the single-command container workflow. | S | Rewrite README around one command, three commands, formulas, outputs, limitations, and architecture. |
| Medium | Compose had a dashboard dependency on API startup, but not API health; CI did not build the container. | S | Add API health dependency and a container-build CI job. |
| Low | There was no root `Makefile` or concise contribution command surface. | S | Add `make run`, `make test`, `make lint`, and `make report`. |

## Prioritized plan

1. Make metric semantics explicit and test every formula and edge case.
2. Add an explicit review decision to the result contract and document it.
3. Tighten the README and supporting architecture/metrics/case-study documentation.
4. Harden Compose startup and add container validation to CI.
5. Re-run local quality gates, generate the reproducible report, smoke-test both services, and verify the final GitHub state.

## Non-findings

The project already had a non-root Docker image, bounded API inputs, dependency/secret/CodeQL workflows, a CI status badge, a synthetic-data warning, and a deterministic batch report path. No production data or secrets were found in tracked files.
