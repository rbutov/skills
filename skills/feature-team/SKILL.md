---
name: feature-team
description: Implement and verify a feature in T3 Code with GPT and Claude, report-only QA and independent review. Use for team delivery across UI, services or business logic. Skip research-only questions, plan-only requests and routine solo edits.
---

# Feature Team

Astra leads, integrates and delivers. Opus maps the codebase, proposes the architecture and owns UI changes. Sol performs report-only QA. Review the actual integrated change in fresh sessions.

## Establish scope

Read the project instructions. Verify any research handoff against the current checkout. Establish the target branch and merge base, or capture the starting tree for local work. Separate pre-existing edits, staged changes and untracked files from your changes. Preserve other work.

Turn the request into observable acceptance checks and exclusions. Identify affected callers, clients, data boundaries and failure paths. Resolve routine details from the code. Ask only about consequential choices the available evidence cannot settle.

## Route in T3 Code

Use only GPT via Codex and Claude via Claude Code. Use the following targets unless the user explicitly changes them within these families.

| Model | Effort | `target.providerInstanceId` | `target.model` | `target.options` |
| --- | --- | --- | --- | --- |
| GPT-6.3 Astra | Extra High | `codex` | `gpt-6.3-astra` | `{"reasoningEffort":"xhigh"}` |
| GPT-6.2 Sol | Extra High | `codex` | `gpt-6.2-sol` | `{"reasoningEffort":"xhigh"}` |
| Claude Opus 5.5 | High | `claudeAgent` | `claude-opus-5-5` | `{"effort":"high"}` |

1. Check the current lead against Astra Extra High using runtime information or a read-only `t3_thread_configure({})`. Report a mismatch or unknown effort. The current turn cannot switch itself. If the lead is outside the allowed families, give restart instructions and do not run the team.
2. Call `orchestrator_capabilities` once per thread before the first `delegate_task`. Resolve the actual instance IDs and confirm model access and effort support where exposed. Recheck only after an error or a user-named provider change.
3. Use `delegate_task` with `mode: "async"` and all three target fields on **every** assignment, retry and recheck. Children have no parent history. Give each a self-contained brief without secrets and forbid further delegation. Follow the returned `next` without polling. Use `task_cancel` for superseded work.
4. If a tool, model or effort is unavailable, name the gap and continue authorized work you can do directly. Never silently downgrade, substitute or bypass T3 with native agents, workflows or CLIs. Distinguish requested settings from confirmed execution.

## Assign the work

Use only relevant roles. Include intent, acceptance checks, base and checkout, assigned paths, project rules, allowed actions and required evidence in every brief. Include the following instruction in discovery, QA and review briefs.

> Report only. No edits, fixes, snapshot updates, changes to settings, data or Git state, publishing, messaging or delegation. Run only authorized non-mutating checks. Describe any check that requires writes and mark it unrun.

- **Opus · codebase and architecture.** For nontrivial changes, send one inspection-only `research` or `design` task. Trace callers, tests and dependencies. Identify the smallest compatible design, migration risks and recovery path.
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

If ownership changes, use a fresh non-author from the other model family. Count paired reviews as one round. Verify findings before fixing. Track fixed, disputed and deferred items with evidence. Have Astra or the assigned author fix confirmed defects and rerun relevant checks. Start fresh reviews for changed behavior with the original brief, changes and outstanding findings. Recheck both sides after contract changes. Skip extra rounds for cosmetic suggestions. Default to three rounds total, extending to five only for a concrete high-consequence issue or explicit request.

## Deliver

State what now works, acceptance results, actual model contributions, review verdicts, remaining risks and unverified behavior. Separate local checks, hosted CI and deployment. Publish only when authorized. Leave PRs open for user review. Never merge, enable auto-merge or deploy without separate explicit authorization.
