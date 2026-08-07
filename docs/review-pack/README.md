# Orbit Review Pack

## Project pitch

Orbit is a lightweight local coding agent harness for repository-grounded engineering tasks. It wraps a model with workspace context, explicit tools, state tracking, memory, run artifacts, and benchmark evidence.

## Architecture map

- `orbit.cli` wires configuration, provider clients, workspace context, and the runtime.
- `orbit.runtime.Orbit` coordinates the agent control surface.
- `orbit.context_manager` builds bounded model context from prefix, memory, history, and the current request.
- `orbit.tools` defines the explicit tool allowlist used by the runtime.
- `orbit.run_store` writes per-run artifacts for review and replay.

## Benchmark evidence

Benchmark runs should preserve reproducibility metadata, task rows, summary counts, and failure categories so reviewers can distinguish runtime regressions from task or provider failures.

## Sample run artifact list

- `.orbit/runs/<run_id>/task_state.json`
- `.orbit/runs/<run_id>/trace.jsonl`
- `.orbit/runs/<run_id>/report.json`
