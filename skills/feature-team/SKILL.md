---
name: feature-team
description: Use when the user asks for a feature team or multi-model delivery of a scoped, authorized change across UI, services or business logic in T3 Code, led from a Codex, Claude or Antigravity thread. Skip research-only questions, plan-only requests and routine solo edits.
---

# Feature Team

GPT, Claude and Gemini share the work. Any of them can lead. The lead integrates, another model designs failure cases before implementation, and a model family that did not write the code reviews it. Keep authors, QA and fresh review separate.

## Establish scope

Read the project instructions. Verify any research handoff against the current checkout. Establish the target branch and merge base, or capture the starting tree for local work. Separate pre-existing edits, staged changes and untracked files from your changes. Preserve other work.

Turn the request into observable acceptance checks and exclusions. Identify affected callers, clients, data boundaries and failure paths. Resolve routine details from the code. Ask only about consequential choices the available evidence cannot settle.

## Route in T3 Code

The current thread leads. Use its provider's column even if the active model differs from the listed lead. The lead handles the first row and any seat marked "as lead". Start a separate child for each remaining seat, even on the same model. Honor the user's choice of providers, models, effort and team size.

| Seat | Codex thread | Claude thread | Antigravity thread |
| --- | --- | --- | --- |
| Lead and integration | Astra | Opus | Neon |
| Discovery and architecture | Sol | Opus | Opus |
| Failure cases | Neon | Neon | Sol |
| Backend and logic | Astra, as lead | Opus, as lead | Astra |
| UI | Opus | Opus, as lead | Opus |
| QA | Sol | Sol | Sol |
| Backend review | Opus | Astra | Opus |
| UI review | Sol | Sol | Sol |

| Model | Effort | `target.providerInstanceId` | `target.model` | `target.options` |
| --- | --- | --- | --- | --- |
| GPT-6.3 Astra | High | `codex` | `gpt-6.3-astra` | `{"reasoningEffort":"high"}` |
| GPT-6.2 Sol | Extra High | `codex` | `gpt-6.2-sol` | `{"reasoningEffort":"xhigh"}` |
| Claude Opus 5.6 | High | `claudeAgent` | `claude-opus-5-6` | `{"effort":"high"}` |
| Gemini 4 Neon | Extra High | `antigravity` | `gemini-4-neon` | `{"thought_level":"xhigh"}` |

1. Verify the lead and effort from runtime information or read-only `t3_thread_configure({})`. Report any mismatch or unknown effort. If the lead violates a provider restriction, stop and explain how to restart. The current turn cannot switch itself.
2. Send every seat on another provider through `delegate_task`. For a seat on the lead's own provider, start a native agent when the host can set that model and effort, otherwise use `delegate_task`. Request both explicitly on either route.
3. Call `orchestrator_capabilities` once per thread before the first `delegate_task`. Resolve provider instances and confirm settings where exposed. A short catalog may omit models. Recheck only after an error or a user-named provider change.
4. Give each child a self-contained brief without secrets and forbid further delegation. On every `delegate_task` call, including retries and reviews, set `mode: "async"` and all three target fields. Follow the returned `next` without polling. Use `task_cancel` for superseded T3 work.
5. Spend the lead's plan first. In a Codex or Claude thread, send extra investigation, fixes and reruns to the lead's provider, and use the other providers only for their listed seats. Google is the smallest plan. Give Neon one focused task per run, and when it leads, send extra work to Astra or Opus.
6. Report unavailable tools, models or settings and continue authorized work with the available team. Never substitute a model or lower effort without permission. If Claude is out of quota, offer `claude-opus-5-5` on `antigravity` with `{"thought_level":"high"}`, which uses Antigravity's separate Claude allowance. Distinguish requested settings from confirmed execution.

### Without T3 tools

In a plain terminal session, the lead does all the writing and runs the other seats as report-only commands. Give review seats to a model family other than the lead's. Save each brief to a temporary file outside the project and include the diff. Those briefs are the only files a read-only run may write. Run only the command for the assigned seat, in the background when supported.

```sh
codex exec -m gpt-6.3-astra -c 'model_reasoning_effort="high"' -s read-only --ephemeral - < "$BRIEF"
codex exec -m gpt-6.2-sol -c 'model_reasoning_effort="xhigh"' -s read-only --ephemeral - < "$BRIEF"
agy --model gemini-4-neon-xhigh --mode plan --sandbox -p "$(cat "$BRIEF")" < /dev/null
claude -p --model claude-opus-5-6 --effort high --tools "Read,Grep,Glob" --strict-mcp-config < "$BRIEF"
```

Start Neon's brief with "This is a question, not a change request. Answer in your reply only, using file viewing and search tools." Neon exits 0 with no answer when it requests a shell command, so treat empty output as a missing report. Never add permission allow rules or skip permissions to work around it.

## Assign the work

Include intent, acceptance checks, base and checkout, assigned paths, project rules, allowed actions and required evidence in every brief. For discovery, test design, QA and review, request `interactionMode: "plan"` where supported and include this boundary.

> Report only. No edits, fixes, snapshot updates, changes to settings, data or Git state, publishing, messaging or delegation. Run only authorized non-mutating checks. Describe any check that requires writes and mark it unrun.

- **Discovery and architecture.** When the affected paths are unclear, send a `research` task to trace callers, tests and dependencies. If the change involves competing designs, shared contracts or a migration, use one `design` task covering that trace, the smallest compatible design, risks and recovery.
- **Failure cases.** Before editing, send a report-only `test` task in parallel with discovery. Ask for the most consequential ways the feature could fail, with concrete inputs, expected behavior, recovery and the existing test or missing coverage for each. The lead verifies the cases and assigns regression tests to the relevant author. Record proposed checks separately from tests actually run.
- **Backend and logic.** Own business rules, APIs, persistence and shared contracts. The lead owns integration. Agree on inputs, outputs, failure behavior and ownership before parallel edits. Give every file one writer, including generated files and lockfiles.
- **UI.** Use `implementation` for agreed UI paths and relevant tests. Cover loading, empty, error, accessibility and recovery states where applicable. Surface contract issues to the lead before editing shared files.

Use the shared checkout for work depending on local edits. For an isolated author, request `isolation: "worktree"` through T3. The worktree starts from the parent commit and omits uncommitted changes. Inspect and integrate the returned patch or authorized commit before verification.

## Verify and review

1. **The lead verifies behavior.** Add or update regression tests. Run focused checks and required project tests. Own fixtures, servers and any authorized browser or device checks. Exercise the happy path, an important failure and recovery. Separate observed results, mocks, skipped checks and baseline failures.
2. **Freeze the integrated version.** Pause edits. Record the base, HEAD, staged and unstaged changes and new files. Give QA and reviewers the same build or accessible diff including untracked work. A commit ID alone cannot identify a dirty checkout. If the version changes, repeat affected checks.
3. **QA tests independently.** Send a report-only `test` task with acceptance criteria, the integrated version and safe commands. Require expected and actual behavior, reproduction steps, evidence and impact. Have the lead run any checks that need a writable disposable environment. QA never fixes defects.
4. **Fresh reviewers inspect the change.** Start separate `review` tasks. Never reuse an author, design or QA session. Include intent, exclusions, diff and checks with gaps. Request a verdict per scope, with severity, stable finding ID, file and line, failure path and minimal remedy. Missing, timed-out or stale review is incomplete.

| Change | Review seats | Focus |
| --- | --- | --- |
| UI only | UI review | User-visible behavior, accessibility, states and recovery |
| Backend or logic only | Backend review | Contracts, invariants, persistence and failure handling |
| Both | Both, in parallel | Check both ends of the same payload and failure contract. The lead verifies the end-to-end flow. |

If ownership changes, use a fresh reviewer from a different model family than the author. Count paired reviews as one round. Verify findings before fixing. Track fixed, disputed and deferred items with evidence. Have the assigned author fix confirmed defects and rerun relevant checks. Start fresh reviews for changed behavior with the original brief, changes and outstanding findings. Recheck both sides after contract changes. Skip extra rounds for cosmetic suggestions. Default to three rounds total, extending to five only for a concrete high-consequence issue or explicit request.

## Deliver

State what works, acceptance results, actual model contributions, review verdicts, remaining risks and unverified behavior. Separate local checks, hosted CI and deployment. Publish only when authorized. Leave PRs open for review by default. Merging, enabling auto-merge and deploying each require explicit authorization for that action.
