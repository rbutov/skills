---
name: ci-triage
description: Diagnose slow, queued, cancelled or failing CI runs, shared runner contention and simulator timeouts. Use for a PR or a portfolio of repositories. Start with read-only evidence and make changes only when requested.
---

# CI Triage

When the user requests hosted coding agents or a local versus cloud benchmark, apply the sibling [cloud-runners](../cloud-runners/SKILL.md) skill before assigning work. Offload only analysis of sanitized evidence. Keep authenticated CI access local. A request to investigate a cloud CI runner alone does not select this mode.

Identify the repository, workflow, event, exact revision and attempt. Check the required status for that revision. Read the first failing step and its upstream inputs before treating a failed aggregate as the cause. Separate a run that never started from a test failure.

## Reconstruct the timeline

For GitHub Actions, use the jobs API for a **single attempt**. With an authorized CLI, pipe the response to [scripts/job_times.py](scripts/job_times.py) from this skill's directory. Substitute the repository, numeric run ID and attempt. Other providers can use the same method with their job timestamps.

```sh
gh api --paginate --slurp "repos/$REPO/actions/runs/$RUN_ID/attempts/$ATTEMPT/jobs?per_page=100" |
  python3 scripts/job_times.py
```

The helper only reads JSON from stdin. It reports elapsed seconds per job and the span from first job creation to last completion. Use workflow timestamps for total PR latency. For a named aggregate, supply its exact job name with `--gate` and one `--needs` for each direct dependency's job name, including all matrix children. Inspect the workflow first. Missing or ambiguous jobs cannot establish readiness. Skipped jobs still need policy review.

- Creation to start can include dependency, concurrency, environment and runner waits. Delay after known prerequisites is an upper bound on runner queue time. Verify runner labels, online state and competing jobs before changing routing.
- Start to finish includes internal locks. Match permit request and acquisition logs, setup, build, tests, retries and artifact collection. Do not count the same wait twice. If one parallel job finishes earlier than another, speeding it up alone may leave the result unchanged.
- For retries, subtract elapsed time, device recovery and evidence collection from the outer deadline. Compare remaining time with the slowest planned shard. Preserve required coverage by test identity. An incomplete run stays incomplete.
- For a missing Git base, verify the exact object before computing changed files. Preserve the required checks if selection fails. For network errors, retry only bounded, safe reads. Keep policy, authentication and certificate failures visible.

## Decide what is worth changing

Compare similar events, revisions and runner types. Report sample size, median, P95 and the largest outlier with and without its incident. Track failed, cancelled and rerun attempts separately. Distinguish job-seconds from elapsed time. Check whether another push superseded work before claiming waste.

Prioritize recurring delays on the critical path. For a portfolio moving into maintenance, compare the expected future workload and reuse across new projects. Propose a reversible pilot with measured baseline, target, failure checks and rollback. Keep modeled savings separate from observed results. Leave busy runners, active simulators, approval rules, billing, quotas and spending limits untouched. Never skip required checks to get a green result.
