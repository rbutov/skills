---
name: cloud-runners
description: Use when the user requests hosted Claude Code or Codex workers, cloud-first or hybrid coding, or a comparison of local and hosted agent speed and laptop load. Works alone or with an existing team or workflow. Skip CI runner diagnosis, deployment, ordinary remote control and local-only work.
---

# Cloud Runners

Keep one lead in the current thread. Use hosted execution for every eligible assignment within the requested scope. Preserve the original skill's roles, model family, effort, independent review, read-only limits and publication rules. A cloud assignment replaces the corresponding local worker. Never launch both for the same job. Planning alone never authorizes execution. User restrictions override fallback routes, including model substitutions, temporary files and posting screenshots. Local execution can still send data to a model provider. Omit restricted inputs on every route.

## Route before starting work

1. Honor explicit destinations. Prefer the assigned provider's cloud for independent implementation, backend work, refactors, analysis, docs, tests and reviews. Use browser tests only with the required browser and permitted network. Keep Xcode, emulators, physical devices, interactive UI, private services, uncommitted inputs and local integration on the appropriate host. Gemini stays on its existing route. Remote Control and linked machines do not count as provider cloud.
2. For each independent task record an ID, dependencies, requested provider/model/effort, destination and reason, input revision, owned paths, permitted actions and acceptance checks. Keep shared contracts and lockfiles under one writer. Run ready tasks in parallel. Default ceilings for this run are two local workers including an active lead, three Claude Cloud and three Codex Cloud. Reduce for other workloads or limited allowance. These are scheduling targets, not provider limits. Start with one per unverified route.
3. Check host delegation rules, installed CLI help, signed-in subscription, available quota and environment. Use `t3 usage limits` as cached evidence when available. Never transfer tokens, use paid credits or fall back to API billing. If access, cost, safety or a required setting is uncertain, hold that assignment and continue independent work. Show the gap. Use a local substitute only within the user's routing choices.
4. Use only approved data. For repository work require authorized GitHub access, a verified remote base SHA and an isolated task branch for each writer. Confirm the remote checkout and SHA before edits. Keep write authorization separate from pushing or opening PRs. Use only the minimum sanitized brief. Never upload a local checkout, credentials, private logs or personal settings. For a synthetic benchmark use a new empty directory without a Git origin and a self-contained prompt. Skip any route that would need extra access.

## Dispatch and reconcile

Use a verified hosted provider through T3 when available. Otherwise use an official CLI only where the host permits external workers. If the host requires native delegation and has no hosted target, provide the prepared brief for a manual handoff and mark it pending. Never invent provider IDs, install an adapter or change T3 settings. A local CLI process can be a viewer for remote work.

- **Codex Cloud.** Check `codex login status`. For a new job use `codex exec --cloud --env <saved-id> --json -` with the brief on stdin. Set supported `--model` and `--effort` explicitly. For a repo-free task omit `--env` and use `--skip-git-repo-check` from the empty directory. Do not inherit local sandbox, ephemeral or output-schema flags. Capture the thread UUID, turn events, final reply and errors separately. Reopen with `codex resume --cloud <uuid>`. To send a new scripted turn to an idle thread use `codex exec resume --cloud --json <uuid> -`.
- **Claude Cloud.** Check `claude auth status` privately. Prefer the hosted GitHub picker and approved environment. `claude --cloud "short public brief"` may bundle local history and tracked edits or fall back to another branch. Use CLI creation only when a GitHub-only launch is assured with the GitHub App, exact pushed branch and no bundle fallback. Otherwise use the picker. Track the hosted session ID and verify model and effort. Pipe a follow-up to `claude -p --cloud <id> --output-format json`. It acknowledges delivery only. Check the hosted session for progress and results. `--teleport` continues locally.
- **Recovery.** Keep IDs and last confirmed state in the lead thread. On timeout, restart or ambiguous submission, reconcile the existing session before retrying. Count uncertain jobs against capacity. Never treat a receipt, disconnect, local stop or exit code alone as completion. Confirm cancellation with the provider. On limits, recheck at reset while active and retry only confirmed unsubmitted work. Hosted jobs can continue while the laptop sleeps. This skill has no background queue.
- **Return.** Verify results against acceptance checks. For code, require the actual base and head, diff, tests and skipped checks. Fetch authorized results into isolated review worktrees, reject ownership drift and verify locally before integration. Report actual execution locations, gaps and blocked tasks. Never auto-merge.

## Compare speed and laptop load when requested

Use a disposable, equivalent workload on each route. Do not repeat real side effects. Keep model, effort, input, acceptance criteria and concurrency matched. Record the settings actually confirmed and disclose any differences in context or tool access. Alternate order, separate warm and cold runs, record other load and power mode, and annotate failures. Start with one pair before increasing concurrency. Stop scaling when the host is under pressure or allowance is low. Measure end-to-end time through verified results. For parallel batches use elapsed wall time and accepted tasks per hour, never the sum of overlapping durations.

On macOS prefix each foreground command with `/usr/bin/time -l -o "$unique_file"` in a private scratch directory. Use a fresh file for each run. For a detached launch time the whole wait separately. Do not compare launch time against completion time. After checking each result, pass only successful matched samples to the bundled helper, relative to this skill folder.

```sh
python3 scripts/compare.py --local "$local_time" --cloud "$cloud_time"
```

Report sample size, medians, failed attempts and caveats. When file writes are prohibited, use existing measurements or report the gap. CPU seconds and maximum RSS describe the measured local processes, including the cloud client. They do not measure the remote VM, total laptop load or simultaneous process-tree memory. Check system pressure, swap and disk growth separately when available. Record battery changes only for comparable unplugged intervals. Keep estimates separate and avoid extrapolating a small pilot to an entire team.
