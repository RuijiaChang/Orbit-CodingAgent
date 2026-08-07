# Pico Resume Data Reproduction Notes

This directory is used to reproduce the core data described in this resume section. The subject of reproduction is the local agent harness metrics on the main branch, not production business data.

## Directory contents

| File | Purpose |
| --- | --- |
| `harness-regression-v2.json` | Results of the fixed harness regression tasks |
| `context-ablation-v2.json` | Long-context governance controlled experiment |
| `memory-ablation-v2.json` | Structured memory controlled experiment |
| `recovery-ablation-v2.json` | checkpoint / resume recovery experiment |
| `pico-benchmark-core-report.md` | Auto-generated core benchmark summary |

Note: this archive only commits verifiable JSON/Markdown results, not temporary workspace copies; each task's summary, verifier, status, and run artifact fields are already written into `harness-regression-v2.json`.

## Reproduction command

Run in the repo root:

```bash
uv run python - <<'PY'
from pathlib import Path
from pico.evaluation.evaluator import run_harness_regression_v2
from pico.evaluation.metrics import (
    run_context_ablation_v2,
    run_memory_ablation_v2,
    run_recovery_ablation_v2,
    write_benchmark_core_report,
)

out = Path("benchmarks/results/main-resume-repro-2026-06-07")
run_harness_regression_v2(
    benchmark_path=Path("benchmarks/coding_tasks.json"),
    artifact_path=out / "harness-regression-v2.json",
    workspace_root=Path("/tmp/pico-main-resume-workspaces"),
)
run_context_ablation_v2(out / "context-ablation-v2.json", repetitions=5)
run_memory_ablation_v2(out / "memory-ablation-v2.json", repetitions=5)
run_recovery_ablation_v2(out / "recovery-ablation-v2.json", repetitions=3)
write_benchmark_core_report(
    report_path=out / "pico-benchmark-core-report.md",
    harness_artifact_path=out / "harness-regression-v2.json",
    context_artifact_path=out / "context-ablation-v2.json",
    memory_artifact_path=out / "memory-ablation-v2.json",
    recovery_artifact_path=out / "recovery-ablation-v2.json",
)
PY
```

## Line-by-line explanation of the data

### 1. Agent Harness architecture design

Resume wording:

> Supports 2 kinds of model backends, 7 kinds of tools, and 3 kinds of run artifacts.

Scope breakdown:

| Number | Where it comes from | How to reproduce/inspect |
| --- | --- | --- |
| 2 kinds of model backends | This is the provider-experiment scope from the early `resume-metrics.md`, not the same as the number of all configurable providers on current main. Current main already supports more provider configuration paths. | `Model backends: 2` in an early local experiment snapshot |
| 7 kinds of tools | 6 base tools in `pico/tools.py`, plus `delegate`, for a total of 7 exposable tools. | `BASE_TOOL_SPECS` has 6: `list_files/read_file/search/run_shell/write_file/patch_file`, and `legal_tool_names()` additionally adds `delegate` |
| 3 kinds of run artifacts | Every run reliably writes `task_state.json`, `trace.jsonl`, and `report.json` to disk. | `task_state_path()`, `trace_path()`, `report_path()` in `pico/run_store.py` |

Interview explanation:

These are not production statistics, but the capability scope of the harness. More precisely, the provider configuration on current main is already more than 2 kinds; if you don't want to be pressed on this, you can change "2 kinds of model backends" to "multi-provider configuration".

### 2. Long-context governance

Resume wording:

> Across 12 long-context configurations, reduced the average prompt length from 7082 to 5664, with an average compression ratio of 16.19% and a maximum compression ratio of 33.28%, while ensuring the current request is not trimmed away.

Original resume scope:

| Metric | Value | Source field |
| --- | --- | --- |
| Config count | 12 | Historical context ablation snapshot: `config_count` |
| Average pre-compression prompt length | 7082.33 | `summary.avg_raw_prompt_chars` |
| Average post-compression prompt length | 5663.67 | `summary.avg_full_prompt_chars` |
| Average compression ratio | 16.19% | `summary.avg_prompt_compression_ratio` |
| Maximum compression ratio | 33.28% | `summary.max_prompt_compression_ratio` |
| Current request preservation rate | 100% | `summary.current_request_preserved_rate` |

This re-run's results:

| Metric | Value | Source field |
| --- | --- | --- |
| Config count | 12 | `context-ablation-v2.json`: `config_count` |
| Average pre-compression prompt length | 6994.33 | `summary.avg_raw_prompt_chars` |
| Average post-compression prompt length | 5575.67 | `summary.avg_full_prompt_chars` |
| Average compression ratio | 16.36% | `summary.avg_prompt_compression_ratio` |
| Maximum compression ratio | 33.59% | `summary.max_prompt_compression_ratio` |
| Current request preservation rate | 100% | `summary.current_request_preserved_rate` |

Why this re-run differs slightly from the resume numbers:

`run_context_ablation_v2()` constructs a fixed matrix of 12 configurations: 3 history levels, 2 note levels, 2 request levels. The prompt text is jointly determined by the prompt template, tool descriptions, and context sections in the current code. After main later changed the prompt/context template, the character counts shift slightly, so this re-run is `6994 -> 5576`, while the original resume snapshot was `7082 -> 5664`. Both prove the same mechanism: after compression the prompt gets shorter, and the current request is not trimmed away.

Interview explanation:

This is context ablation, not user traffic statistics. The experiment reliably generates 12 long-context pressure configurations, compares the prompt character counts before and after enabling context governance, and checks whether the current request is still preserved.

### 3. Structured memory system

Resume wording:

> Across 12 memory-dependent tasks, the number of repeated file reads in the follow-up phase dropped from 60 to 0, and no additional tool calls were needed to re-confirm facts already obtained.

This re-run's results:

| Metric | Value | Source field |
| --- | --- | --- |
| Task count | 12 | `memory-ablation-v2.json`: `task_count` |
| Runs per variant | 60 | `runs_per_variant`, 12 tasks x 5 repetitions |
| memory off repeated reads | 60 | `variants.memory_off.repeated_reads` |
| memory on repeated reads | 0 | `variants.memory_on.repeated_reads` |
| memory off average tool steps | 1.00 | `variants.memory_off.avg_tool_steps` |
| memory on average tool steps | 0.00 | `variants.memory_on.avg_tool_steps` |
| memory on correct rate | 100% | `variants.memory_on.correct_rate` |
| memory hit rate | 100% | `variants.memory_on.memory_hit_rate` |

How it was measured:

`run_memory_ablation_v2(repetitions=5)` internally constructs 12 memory dependency tasks, split into three categories: `fact_lookup`, `edit_dependency`, and `history_reference`. Each task is run under three variants: `memory_off`, `memory_irrelevant`, and `memory_on`.

The way repeated reads are judged is by checking whether the follow-up phase still needs tool file reads to confirm facts. When `memory_on`, the relevant facts have already entered recallable memory, so tool steps drop from 1 to 0, and repeated reads drop from 60 to 0.

### 4. Task recovery mechanism

Resume wording:

> Covers 10 recovery scenarios, with a 100% workspace drift detection rate, and no cases of wrongly trusting stale state and continuing execution.

This re-run's results:

| Metric | Value | Source field |
| --- | --- | --- |
| Recovery task count | 10 | `recovery-ablation-v2.json`: `task_count` |
| Runs per variant | 30 | 10 tasks x 3 repetitions |
| resume enabled success rate | 90% | `variants.resume_enabled.summary.resume_success_rate` |
| stale reanchor rate | 100% | `variants.resume_enabled.summary.stale_reanchor_rate` |
| workspace drift detection rate | 100% | `variants.resume_enabled.summary.workspace_drift_detection_rate` |
| false accept rate | 0% | `variants.resume_enabled.summary.resume_false_accept_rate` |

How it was measured:

`run_recovery_ablation_v2(repetitions=3)` constructs 10 recovery-related tasks, covering categories such as checkpoint resume, partial stale, workspace mismatch, schema mismatch, and partial success recovery. Each task is run under two variants: `resume_enabled` and `resume_disabled`.

Note: not all 10 are workspace drift. Workspace drift is one of the subcategories. In this re-run, the drift sub-scenario has 2 tasks, each repeated 3 times, for 6 runs total; drift was detected in all 6, so the drift detection rate is 100%. `false_accept_rate=0%` means there were no cases where the checkpoint had already expired but the system still wrongly trusted the stale state and continued execution.

More rigorous resume wording:

> Covers 10 checkpoint / resume recovery scenarios, of which the workspace drift sub-scenario was detected 6/6, with 0 false accepts.

### 5. Tool safety and run governance

Resume wording:

> Maintains a 100% pass rate, 100% within-budget completion rate, and 100% verifier pass rate on the fixed regression tasks.

This re-run's results:

| Metric | Value | Source field |
| --- | --- | --- |
| Fixed task count | 12 | `harness-regression-v2.json`: `summary.total_tasks` |
| Passed count | 12 | `summary.passed` |
| Failed count | 0 | `summary.failed` |
| Pass rate | 100% | `summary.pass_rate` |
| Within-budget completion count | 12 | `summary.within_budget` |
| Within-budget completion rate | 100% | `summary.within_budget_rate` |
| verifier pass count | 12 | `summary.verifier_passes` |
| verifier pass rate | 100% | `summary.verifier_pass_rate` |

How it was measured:

`run_harness_regression_v2()` reads the 12 fixed tasks in `benchmarks/coding_tasks.json`. Each task copies a fixture workspace, runs the agent with deterministic scripted model output, and then checks the final workspace and run artifacts using each task's own verifier command, not just the model's final answer.

This set of tasks covers scenarios such as README patch, invalid patch recovery, path escape recovery, repeated read recovery, context reduction checkpoint, freshness reanchor resume, workspace mismatch resume, and durable memory promotion accept/reject.

### 6. Evaluation and audit loop

Resume wording:

> Split the evaluation into several layers: harness regression, context governance, memory gains, and recovery correctness.

Corresponding artifacts:

| Layer | Artifact |
| --- | --- |
| harness regression | `harness-regression-v2.json` |
| context governance | `context-ablation-v2.json` |
| memory gains | `memory-ablation-v2.json` |
| recovery correctness | `recovery-ablation-v2.json` |
| summary report | `pico-benchmark-core-report.md` |

The focus of this layer is not a single overall score, but testing different problems separately: runtime contract stability, context module gains, memory module gains, and recovery boundary correctness each have independent evidence.

## Suggested interview framing

If asked "where does this data come from", you can answer like this:

> This is not production user data; it's a set of fixed benchmarks and ablation experiments I designed to validate a few key modules of the agent harness. The fixed regression tasks use verifiers to check the final workspace state; the context experiment uses 12 pressure configurations to compare prompt character counts before and after compression; the memory experiment compares whether the follow-up re-reads files with memory on/off; the recovery experiment covers scenarios such as checkpoint, partial stale, workspace mismatch, and schema mismatch, and measures drift detection and false accept. Every run writes `task_state.json`, `trace.jsonl`, and `report.json`, so it's not just about the model saying it finished.
