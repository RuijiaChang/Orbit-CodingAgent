# Pico Benchmark Core Report

This benchmark round narrows to only four layers: Harness regression, context ablation, working memory ablation, and recovery ablation. It does not mix in other conclusions about provider, run aggregation, or durable memory.

## Harness Regression
- Fixed regression task count: 12
- pass_rate: 100.00%
- within_budget_rate: 100.00%
- verifier_pass_rate: 100.00%

## Context Ablation
- Config count: 12
- avg_full_prompt_chars: 5575.67
- avg_raw_prompt_chars: 6994.33
- avg_prompt_compression_ratio: 16.36%
- max_prompt_compression_ratio: 33.59%
- current_request_preserved_rate: 100.00%

## Working Memory Ablation
- memory_on repeated_reads: 0
- memory_off repeated_reads: 60
- memory_on avg_tool_steps: 0.00
- memory_on correct_rate: 100.00%
- memory_hit_rate: 100.00%

## Recovery / Resume Ablation
- resume_success_rate: 90.00%
- stale_reanchor_rate: 100.00%
- workspace_drift_detection_rate: 100.00%
- resume_false_accept_rate: 0.00%

## Metrics safe to put on a resume
- avg_full_prompt_chars
- avg_raw_prompt_chars
- avg_prompt_compression_ratio
- max_prompt_compression_ratio
- repeated_reads
- avg_tool_steps
- correct_rate
- resume_success_rate
- workspace_drift_detection_rate
- resume_false_accept_rate

## Metrics suitable only for docs / interview deep-dives
- current_request_preserved_rate
- memory_hit_rate
- stale_reanchor_rate
- failure_category_counts

## Scope boundaries
- Harness regression only proves the runtime contract is stable, not the provider ceiling.
- The context, memory, and recovery layers only prove per-module gains; they are not written together with the provider benchmark.
