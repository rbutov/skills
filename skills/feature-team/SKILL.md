---
name: feature-team
description: Implement and verify a feature in T3 Code with independent test design, report-only QA and fresh review. Use for team delivery across UI, services or business logic. Skip research-only questions, plan-only requests and routine solo edits.
---

# Feature Team

Astra leads and integrates. Opus maps the codebase and owns UI changes. Neon designs failure cases before implementation. Sol checks the integrated result. Keep authors, QA and fresh review separate.

## Establish scope

Read the project instructions. Verify any research handoff against the current checkout. Establish the target branch and merge base, or capture the starting tree for local work. Separate pre-existing edits, staged changes and untracked files from your changes. Preserve other work.

Turn the request into observable acceptance checks and exclusions. Identify affected callers, clients, data boundaries and failure paths. Resolve routine details from the code. Ask only about consequential choices the available evidence cannot settle.

## Route in T3 Code

Use the models below by default. Honor the user's choice of providers, models and team size.

| Model | Effort | `target.providerInstanceId` | `target.model` | `target.options` |
| --- | --- | --- | --- | --- |
| GPT-6.3 Astra | Extra High | `codex` | `gpt-6.3-astra` | `{"reasoningEffort":"xhigh"}` |
| GPT-6.2 Sol | Extra High | `codex` | `gpt-6.2-sol` | `{"reasoningEffort":"xhigh"}` |
| Claude Opus 5.5 | High | `claudeAgent` | `claude-opus-5-5` | `{"effort":"high"}` |
| Gemini 4 Neon | High | `antigravity` | `gemini-4-neon` | `{"thought_level":"high"}` |

1. Verify the lead and effort from runtime information or read-only `t3_thread_configure({})`. Report any mismatch or unknown effort. If the lead violates a provider restriction, stop and explain how to restart. The current turn cannot switch itself.
2. From Codex, route Opus and Neon through `delegate_task`. For Sol, follow host rules for same-provider work, using native agents when required. Request the model and effort explicitly on either route.
3. Call `orchestrator_capabilities` once per thread before the first `delegate_task`. Resolve provider instances and confirm settings where exposed. A short catalog may omit models. Recheck only after an error or a user-named provider change.
4. Give each child a self-contained brief without secrets and forbid further delegation. On every `delegate_task` call, including retries and reviews, set `mode: "async"` and all three target fields. Follow the returned `next` without polling. Use `task_cancel` for superseded T3 work.
5. Report unavailable tools, models or settings and continue authorized work with the available team. Never substitute a model or lower effort without permission. Distinguish requested settings from confirmed execution.

## Assign the work

Include intent, acceptance checks, base and checkout, assigned paths, project rules, allowed actions and required evidence in every brief. For discovery, test design, QA and review, request `interactionMode: "plan"` where supported and include this boundary.

> Report only. No edits, fixes, snapshot updates, changes to settings, data or Git state, publishing, messaging or delegation. Run only authorized non-mutating checks. Describe any check that requires writes and mark it unrun.

- **Opus · codebase and architecture.** When the affected paths are unclear, send a `research` task to trace callers, tests and dependencies. If the change involves competing designs, shared contracts or a migration, use one `design` task covering that trace, the smallest compatible design, risks and recovery.
- **Neon · test design.** Before editing, send a report-only `test` task in parallel with discovery. Ask for the most consequential ways the feature could fail, with concrete inputs, expected behavior, recovery and the existing test or missing coverage for each. Have Astra verify the cases and assign regression tests to the relevant author. Record proposed checks separately from tests actually run.
- **Astra · backend and logic.** Own business rules, APIs, persistence, shared contracts and integration. Agree on inputs, outputs, failure behavior and ownership before parallel edits. Give every file one writer, including generated files and lockfiles.
- **Opus · frontend.** Use `implementation` for agreed UI paths and relevant tests. Cover loading, empty, error, accessibility and recovery states where applicable. Surface contract issues to Astra before editing shared files.

Use the shared checkout for work depending on local edits. For an isolated author, request `isolation: "worktree"` through T3. The worktree starts from the parent commit and omits uncommitted changes. Inspect and integrate the returned patch or authorized commit before verification.

## Verify and review

1. **Astra verifies behavior.** Add or update regression tests. Run focused checks and required project tests. Own fixtures, servers and any authorized browser or device checks. Exercise the happy path, an important failure and recovery. Separate observed results, mocks, skipped checks and baseline failures.
2. **Freeze the integrated version.** Pause edits. Record the base, HEAD, staged and unstaged changes and new files. Give QA and reviewers the same build or accessible diff including untracked work. A commit ID alone cannot identify a dirty checkout. If the version changes, repeat affected checks.
3. **Sol tests independently.** Send a report-only `test` task with acceptance criteria, the integrated version and safe commands. Require expected and actual behavior, reproduction steps, evidence and impact. Have the lead run any checks that need a writable disposable environment. QA never fixes defects.
4. **Fresh reviewers inspect the change.** Start separate `review` tasks. Never reuse an author, design or QA session. Include intent, exclusions, diff and checks with gaps. Request a verdict per scope, with severity, stable finding ID, file and line, failure path and minimal remedy. Missing, timed-out or stale review is incomplete.

| Change | Independent reviewer | Focus |
| --- | --- | --- |
| UI only | Sol | User-visible behavior, accessibility, states and recovery |
| Backend or logic only | Opus | Contracts, invariants, persistence and failure handling |
| Both | Sol for UI and Opus for backend, in parallel | Check both ends of the same payload and failure contract. Astra verifies the end-to-end flow. |

If ownership changes, use a fresh reviewer from a different model family than the author. Count paired reviews as one round. Verify findings before fixing. Track fixed, disputed and deferred items with evidence. Have Astra or the assigned author fix confirmed defects and rerun relevant checks. Start fresh reviews for changed behavior with the original brief, changes and outstanding findings. Recheck both sides after contract changes. Skip extra rounds for cosmetic suggestions. Default to three rounds total, extending to five only for a concrete high-consequence issue or explicit request.

## Deliver

State what works, acceptance results, actual model contributions, review verdicts, remaining risks and unverified behavior. Separate local checks, hosted CI and deployment. Publish only when authorized. Leave PRs open for review by default. Merging, enabling auto-merge and deploying each require explicit authorization for that action.
