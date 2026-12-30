---
name: opus-neon-team
description: Use when the user asks for an Opus and Neon team, a Claude plus Gemini team, or multi-model work without GPT in T3 Code, for a scoped change or a question that needs checked evidence. Skip routine solo edits and requests that want GPT, Astra or Sol on the team.
---

# Opus + Neon Team

When the user requests hosted coding agents or a local versus cloud benchmark, apply the sibling [cloud-runners](../cloud-runners/SKILL.md) skill before assigning work. Replace only the launch method for hosted seats. Keep all role and review restrictions. Use Claude Cloud only for eligible fresh Opus seats. Keep the lead and both Neon checks on their existing routes.

Opus leads, investigates, writes all the code and tests it. Neon gets two focused tasks per run, one before the work and one after it, because it brings a different model family and has the smallest plan. No GPT seats.

## Route in T3 Code

Lead from a Claude thread. Use only delegation routes authorized by the host. In a Codex or Antigravity thread, stop and ask the user to start this skill in a Claude thread, since the current turn cannot switch itself.

| Seat | Model | How it runs | Tasks |
| --- | --- | --- | --- |
| Lead and integration | Opus | This thread | All integration and decisions |
| Discovery | Opus | Fresh agent | When the affected paths are unclear |
| Failure cases | Neon | `delegate_task`, role `test` | One, before editing |
| Backend, logic and UI | Opus | This thread | All code and regression tests |
| QA | Opus | Fresh agent | One, on the integrated version |
| Final review | Neon | `delegate_task`, role `review` | One, covering the whole diff |
| Fix check | Opus | Fresh agent | One per round of fixes |

| Model | Effort | `target.providerInstanceId` | `target.model` | `target.options` |
| --- | --- | --- | --- | --- |
| Claude Opus 5.6 | High | `claudeAgent` | `claude-opus-5-6` | `{"effort":"high"}` |
| Gemini 4 Neon | Extra High | `antigravity` | `gemini-4-neon` | `{"thought_level":"xhigh"}` |

1. Verify the lead's model and effort from runtime information or read-only `t3_thread_configure({})`. Report any mismatch.
2. Start each fresh Opus agent as a native agent with model `opus` and effort `high`. If the host cannot set both, use `delegate_task` with the Opus target above.
3. Call `orchestrator_capabilities` once per thread before the first `delegate_task`. A short catalog may omit models. On every `delegate_task` call, set `mode: "async"` and all three target fields, then follow the returned `next` without polling.
4. Give each child a self-contained brief without secrets. Include intent, acceptance checks, base and checkout, project rules and required evidence. Request `interactionMode: "plan"` where supported and include this boundary.

> Report only. No edits, fixes, changes to settings, data or Git state, publishing, messaging or delegation. Run only authorized non-mutating checks. Describe any check that requires writes and mark it unrun.

Honor the user's choice of models, effort and team size. Keep the team within Opus and Neon. Do not substitute another model or lower effort without permission.

### Without T3 tools

Run Neon from the terminal in a report-only mode. Prepare a private temporary brief outside the project. Include the relevant sanitized diff or evidence. Exclude secrets and private data from command arguments.

```sh
agy --model gemini-4-neon-xhigh --mode plan --sandbox -p "$(cat "$BRIEF")" < /dev/null
```

Start the brief with "This is a question, not a change request. Answer in your reply only, using file viewing and search tools." Neon exits 0 with no answer when it requests a shell command, so treat empty output as a missing report. Never add permission allow rules or skip permissions to work around it.

## Deliver a change

1. **Scope.** Read the project instructions. Record the base and separate pre-existing edits from yours. Turn the request into observable acceptance checks and exclusions.
2. **Failure cases.** Ask Neon for the most consequential ways the change could fail, with concrete inputs, expected behavior and the existing test or missing coverage for each. Verify each case and turn the valid ones into regression tests.
3. **Build.** Implement the change and run focused checks and required project tests. Exercise the happy path, an important failure and recovery. Keep expensive builds and device sessions under one owner. For UI changes, capture matching before and after views from the running product with safe fixtures, inspect them and show the result in chat.
4. **QA.** Freeze the integrated version, including untracked files. Give a fresh Opus agent the acceptance checks and safe commands. Require expected and actual behavior, reproduction steps and impact. Share build evidence from the exact revision. QA should probe a distinct risk before repeating an expensive run. Fix confirmed defects before the final review.
5. **Final review.** Send Neon the whole diff in one brief, backend and UI together, with intent, exclusions, checks run and known gaps. Request a verdict with severity, file and line, failure path and minimal remedy for each finding.
6. **Fix check.** Verify each finding, fix the confirmed ones and rerun the checks. Give a fresh Opus agent the findings and the fix diff to confirm each is resolved and nothing regressed. Stop after three rounds and report what remains.

## Answer a question

For research, a diagnosis or a comparison, stay read-only. Neon's first task checks the assumption most likely to change the answer, using a different source or method and without seeing Opus's conclusion. Opus gathers the primary evidence and drafts the answer. Neon's second task looks for claims in the draft that fail against the original sources. Skip the build, QA and fix check steps.

## When a model is unavailable

- **Neon is missing, out of quota or returns nothing.** Give its remaining task to a fresh Opus agent unless the user requires cross-family coverage. In that case, flag the missing review and continue other permitted work. Report that seat as same-family review and state that the cross-family check did not happen.
- **Opus is out of quota.** Offer `claude-opus-5-5` on `antigravity` with `{"thought_level":"high"}`, which uses Antigravity's separate Claude allowance. Wait for permission. Antigravity does not offer Opus 5.6.

## Report

State what works, acceptance results, which model did what, review verdicts, remaining risks and unverified behavior. Distinguish local verification, hosted checks, merge and production. Leave service quotas and spending limits unchanged. Publish, merge or deploy only when the user authorized that action.
