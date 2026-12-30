---
name: feature-team
description: Use when the user asks for a feature team or multi-model delivery of a scoped, authorized change across UI, services or business logic in T3 Code, led from a Codex, Claude or Antigravity thread. Skip research-only questions, plan-only requests and routine solo edits.
---

# Feature Team

When the user requests hosted coding agents or a local versus cloud benchmark, apply the sibling [cloud-runners](../cloud-runners/SKILL.md) skill before assigning work. Replace only the launch method for hosted seats. Keep all role and review restrictions. Give hosted authors disjoint paths. Keep device checks and integration with the lead.

GPT, Claude and Gemini share the work. Any of them can lead. The lead integrates, another model designs failure cases before implementation, and a model family that did not write the code reviews it. Keep authors, QA and fresh review separate.

## Establish scope

Read the project instructions. Verify any research handoff against the current checkout. Establish the target branch and merge base, or capture the starting tree for local work. Separate pre-existing edits, staged changes and untracked files from your changes. Preserve other work.

Turn the request into observable acceptance checks and exclusions. Identify affected callers, clients, data boundaries and failure paths. Find the affected screen on every platform by feature, not file name, and change them all unless the user limits the scope. A platform mentioned only as the place a problem was seen is not a limit. Resolve routine details from the code. Ask only about consequential choices the available evidence cannot settle.

For a broad polish request, identify the user journey and rank concrete defects by impact. Check the existing design language before changing shared UI. Agree on observable before and after states in the brief. Use the same evidence for implementation, QA and the final comparison. Keep unrelated redesigns out of a maintenance fix.

### Size the team

| Change | Seats |
| --- | --- |
| **Small.** One visual property, some text or one setting, with no effect on logic, data, contracts, security or shared styles | The author seat and its matching review seat |
| **Everything else** | Failure cases, QA and the author and review seats for the affected scopes. Add discovery when the affected paths are unclear |

The rest of this skill applies only to the selected seats. For a small change, the lead considers failure cases while verifying and starts no extra agents. The lead always integrates and verifies. Capture pictures for visible changes. If a small change grows, add the missing seats before continuing.

## Route in T3 Code

The current thread leads. Use its provider's column even if the active model differs from the listed lead. The lead handles the first row and any seat marked "as lead". Start a separate child for each remaining seat, even on the same model. Honor the user's choice of providers, models, effort and team size. Use these roles within the active host's delegation permissions. If a seat cannot run, do the permitted work directly and mark independent coverage missing.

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
4. Give each child one decision or deliverable, the revision and a small evidence packet without secrets. Forbid further delegation. Reuse verified facts across tasks while keeping independent judgments separate. On every `delegate_task` call, including retries and reviews, set `mode: "async"` and all three target fields. Follow the returned `next` without polling. If a finished child returns only a progress note, read its thread for the report. Use `task_cancel` for superseded T3 work.
5. Spend the lead's plan first. In a Codex or Claude thread, send extra investigation, fixes and reruns to the lead's provider, and use the other providers only for their listed seats. Google is the smallest plan. Give Neon one focused task per run, and when it leads, send extra work to Astra or Opus.
6. Report unavailable tools, models or settings and continue authorized work with the available team. Never substitute a model or lower effort without permission. When a provider runs out of quota, name the blocked seats and the reset time if known, finish the other work and offer a substitute for each. A reviewer's substitute must come from a different model family than the author. When Claude is the exhausted provider, offer `claude-opus-5-5` on `antigravity` with `{"thought_level":"high"}`, which uses Antigravity's separate Claude allowance. Distinguish requested settings from confirmed execution.

### Without T3 tools

In a plain terminal session, the lead does all the writing and runs the other seats as report-only commands. Give review seats to a model family other than the lead's. Save each brief to a private temporary file outside the project. Include only the relevant sanitized diff or evidence. Never put credentials, private URLs or sensitive records in a command argument. Those briefs are the only files a read-only run may write. Run only the command for the assigned seat, in the background when supported.

```sh
codex exec -m gpt-6.3-astra -c 'model_reasoning_effort="high"' -s read-only --ephemeral - < "$BRIEF"
codex exec -m gpt-6.2-sol -c 'model_reasoning_effort="xhigh"' -s read-only --ephemeral - < "$BRIEF"
agy --model gemini-4-neon-xhigh --mode plan --sandbox -p "$(cat "$BRIEF")" < /dev/null
claude -p --model claude-opus-5-6 --effort high --tools "Read,Grep,Glob" --strict-mcp-config < "$BRIEF"
```

Start Neon's brief with "This is a question, not a change request. Answer in your reply only, using file viewing and search tools." Neon can exit 0 with no answer when it requests a shell command. Treat empty output as a missing report. Never add permission allow rules or skip permissions to work around it.

## Assign the work

Include intent, acceptance checks, base and checkout, assigned paths, project rules, allowed actions and required evidence in every brief. For discovery, test design, QA and review, request `interactionMode: "plan"` where supported and include this boundary.

> Report only. No edits, fixes, snapshot updates, changes to settings, data or Git state, publishing, messaging or delegation. Run only authorized non-mutating checks. Describe any check that requires writes and mark it unrun.

- **Discovery and architecture.** When the affected paths are unclear, send a `research` task to trace callers, tests and dependencies. If the change involves competing designs, shared contracts or a migration, use one `design` task covering that trace, the smallest compatible design, risks and recovery.
- **Failure cases.** Before editing, send a report-only `test` task in parallel with discovery. Ask for the most consequential ways the feature could fail, with concrete inputs, expected behavior, recovery and the existing test or missing coverage for each. The lead verifies the cases and assigns regression tests to the relevant author. Record proposed checks separately from tests actually run.
- **Backend and logic.** Own business rules, APIs, persistence and shared contracts. The lead owns integration. Agree on inputs, outputs, failure behavior and ownership before parallel edits. Give every file one writer, including generated files and lockfiles.
- **UI.** Use `implementation` for agreed UI paths and relevant tests. Cover loading, empty, error, accessibility and recovery states where applicable. Surface contract issues to the lead before editing shared files.

Use the shared checkout for work depending on local edits. For an isolated author, request `isolation: "worktree"` through T3. The worktree starts from the parent commit and omits uncommitted changes. Inspect and integrate the returned patch or authorized commit before verification.

## Coordinate expensive work

The lead owns shared simulators, servers and build slots. Before starting an expensive check, look for a matching run on the same revision, inputs, environment and test selection. Share its result with QA and reviewers. Give independent checks different failure cases. Keep unrelated running tasks and their devices intact.

When a PR is authorized, group related fixes into a coherent push after focused checks. Respect the project's draft and required-check rules. If CI stops, identify the first failed prerequisite and distinguish runner wait, local resource wait and test runtime. Verify the remaining time before retrying. Report quota or billing blocks without changing limits.

## Verify and review

1. **The lead verifies behavior.** Have the assigned author add or update regression tests. Run focused checks and required project tests. Own fixtures, servers and any authorized browser or device checks. Exercise the happy path, an important failure and recovery. Separate observed results, mocks, skipped checks and baseline failures.
2. **Freeze the integrated version.** Pause edits. Record the base, HEAD, staged and unstaged changes and new files. Give QA and reviewers the same build or accessible diff including untracked work. A commit ID alone cannot identify a dirty checkout. If the version changes, repeat affected checks.
3. **QA tests independently.** Send a report-only `test` task with acceptance criteria, the integrated version and safe commands. Require expected and actual behavior, reproduction steps, evidence and impact. Have the lead run any checks that need a writable disposable environment. QA never fixes defects.
4. **Fresh reviewers inspect the change.** Start separate `review` tasks. Never reuse an author, design or QA session. Include intent, exclusions, diff and checks with gaps. Request a verdict per scope, and for each finding a stable ID, file and line, failure path, minimal remedy and one label, **blocking** or **minor**. A finding blocks when it fails an acceptance check, breaks something that worked, crashes, or loses or exposes data or money. A scope without blocking findings is approved. Missing, timed-out or stale review is incomplete.

| Change | Review seats | Focus |
| --- | --- | --- |
| UI only | UI review | User-visible behavior, accessibility, states and recovery |
| Backend or logic only | Backend review | Contracts, invariants, persistence and failure handling |
| Both | Both, in parallel | Check both ends of the same payload and failure contract. The lead verifies the end-to-end flow. |

If ownership changes, use a fresh reviewer from a different model family than the author. Count paired reviews as one round. Verify findings before fixing. Track fixed, disputed and deferred items with evidence. Have the assigned author fix confirmed defects and rerun relevant checks. Fix minor findings without another round, or list them as deferred.

Start another round only when a blocking fix changed behavior, or when code changed after the last review for any reason other than a minor finding, such as a CI fix. Give fresh reviewers the original brief, the outstanding findings and everything changed since the last reviewed version, and ask only whether the fixes hold and what the changes broke. Recheck both sides after contract changes. Stop after three rounds, or five for a concrete high-consequence issue or explicit request, and report what is still open.

## Show UI changes

When the change alters anything a user sees, post pictures of it in the chat. The user confirms the result by looking, often on a phone, so a file link, a description or passing tests cannot stand in for the picture. The pictures are part of every UI request made with this skill. Capture apps with the T3 device tools. Capture web pages with the project's own browser or screenshot runner, or with `preview_*` when it has none. Follow each tool's rules. If one still needs the user's permission, ask before merging instead of skipping the picture.

1. **Before.** Capture the affected screens before editing. A screenshot the user sent of the old state also works. If you missed this step, run the base version from a separate checkout and leave the working tree alone.
2. **After.** Capture the same screens in the real running app, never a mockup, from the frozen version, with the same device, theme and sample data. Cover every changed platform and each changed state. Retake and repost any picture a later fix makes stale.
3. **Check.** Open every picture. Confirm that it shows the change and contains no private data. Save it under `~/.agents/pictures/<project>-<branch>/`, because pictures in temporary folders, build output and worktrees disappear from the chat after cleanup.
4. **Post.** Embed each picture with a caption naming the platform and state, like `![iPhone, after, avatar in the right corner](/absolute/path/iphone-after.png)`. For before and after pairs or more than four pictures, use one `html_render` page, with phone screens side by side and wide screens stacked. Check it first with `html_preview` at 360 pixels wide. If a picture does not load, embed the pictures with Markdown instead. Embed a short recording for motion.

If a platform cannot be opened, post the others and name the missing picture, the reason and what would fix it. This alone does not hold an authorized merge, but report it before merging. Outside T3, list the file paths.

Post the pictures before any merge. Use the final reply when the PR stays open, and `send_to_user` or `html_render` when the run continues to a merge the user already authorized.

## Deliver

Write the final reply in this order.

1. **Result.** What works now and the acceptance results.
2. **Pictures.** Required for a UI change. If they are already in the chat and still current, point to them instead of posting them again. If any are missing, say which and why.
3. **Checks.** Review verdicts, actual model contributions, deferred findings, remaining risks and unverified behavior. Separate local checks, hosted CI and deployment.
4. **Status.** Whether the work is local, pushed, in an open PR or merged, and any action that actually requires the user.

Publish only when authorized. Leave PRs open for review by default.

A request to merge, such as "finish and merge", covers this run's work from commit to merged PR, even when it arrives in the first message. Commit only this run's changes, leaving earlier edits intact, push, open the PR, wait for required checks, resolve review comments, merge and confirm the target branch. Merge only the exact commit that passed review and checks, including any verified minor fixes. If the PR head differs, find out why before merging. Hold the merge and explain when a required check fails, a blocking finding is open or disputed, or a required review is missing. After merge, clean up only disposable resources owned by this run. Preserve shared devices, active processes, local files including ignored data, and worktrees or branches with other work. Enabling auto-merge, deploying and releasing each require their own explicit authorization, so ask first when merging would deploy to production.
