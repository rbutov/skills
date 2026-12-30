# Development skills

Five individual workflows, three multi-model teams and an optional cloud routing skill for T3 Code. Use a workflow directly for a focused task. When you want several models, choose a team and give its lead the relevant workflow. `research-team` and `feature-team` put GPT, Claude and Gemini on one team. Start them from a **Codex**, **Claude** or **Antigravity** thread. That model leads and T3 delegates the other seats, so a full run draws on all three subscriptions. `opus-neon-team` uses only Claude and Gemini, with Opus doing most of the work.

The installer copies the skills to the folder each app reads. It runs offline with Python 3.9+ and needs no packages or administrator access.

| App | Folder |
| --- | --- |
| Codex | `~/.agents/skills/` |
| Claude Code | `~/.claude/skills/` |
| Antigravity | `~/.gemini/config/skills/` |

| Skill | Use it when | Result |
| --- | --- | --- |
| [`project-kickoff`](skills/project-kickoff/SKILL.md) | Start a new product | First user journey and a reproducible check |
| [`ui-polish`](skills/ui-polish/SKILL.md) | Refine an existing screen | Matched captures and interaction checks |
| [`maintenance-fix`](skills/maintenance-fix/SKILL.md) | Resolve a shipped regression | Focused fix with compatibility evidence |
| [`ci-triage`](skills/ci-triage/SKILL.md) | Investigate failed or slow checks | Timeline, likely cause and next experiment |
| [`release-readiness`](skills/release-readiness/SKILL.md) | Assess a build or store draft | Decision per destination and remaining blockers |
| [`cloud-runners`](skills/cloud-runners/SKILL.md) | You want hosted workers or a matched local comparison | Verified results, execution locations and laptop load when measured |
| [`research-team`](skills/research-team/SKILL.md) | You need evidence before choosing a direction | Reviewed recommendation and optional handoff |
| [`feature-team`](skills/feature-team/SKILL.md) | The scope is clear and implementation is authorized | Integrated change, test evidence and review findings |
| [`opus-neon-team`](skills/opus-neon-team/SKILL.md) | You want Claude Opus to do the work without GPT | Change or answer from Opus, challenged twice by Neon |

To install just these skills, follow the steps below. For a complete laptop setup, use [dotfiles](https://github.com/rbutov/dotfiles#readme). Its personal profile can run this installer for you.

## Standalone install

You need Python 3.9 or newer. This repository is public, so no GitHub account, token or GitHub CLI is needed.

**Without Git**, [download the ZIP](https://github.com/rbutov/skills/archive/refs/heads/main.zip), extract it, open a terminal in `skills-main` and skip to the installer commands for your system.

**With Git**, clone once for future updates. If you already have a trusted clone, open its folder and skip cloning.

```sh
mkdir -p "$HOME/code" && cd "$HOME/code" || exit
[ -d skills/.git ] || git clone https://github.com/rbutov/skills.git || exit
cd skills || exit
```

On macOS or Linux, run from the folder containing `install.py`.

```sh
python3 install.py --dry-run
python3 install.py
python3 install.py --check
```

On Windows, use PowerShell. Skip the first three lines if you already opened the extracted folder or checkout.

```powershell
git clone https://github.com/rbutov/skills.git
if ($LASTEXITCODE) { throw "Could not clone skills" }
Set-Location skills
py -3 install.py --dry-run
py -3 install.py
py -3 install.py --check
```

The installer lists each skill folder as `Up to date`, `Missing` or `Different`.

| Command | What it does |
| --- | --- |
| `install.py --dry-run` | Previews the changes and writes nothing |
| `install.py` | Adds missing skills. Stops before writing anything if an installed copy differs |
| `install.py --check` | Compares every installed copy with this checkout. Exits with code 1 if any are missing or different |
| `install.py --replace` | Backs up copies that differ, then installs this version. See [Update or recover](#update-or-recover) |

If an install fails or you press Ctrl-C while folders are being swapped, the installer tries to put the previous copies back. It names any folder it could not restore, and that copy stays in the backup.

## Choose a workflow

Try one request at a time. Each of these works with a single agent. The lead can also use a workflow inside a team without duplicating builds or launching another team.

```text
$project-kickoff Build the first offline flow for a new app. Save an item, restart and reopen it. Keep everything local.
$ui-polish Check this screen at large text sizes and fix clipping. Show the same screen before and after.
$maintenance-fix Reproduce this upgrade regression using a saved fixture. Verify that a fresh install still works.
$ci-triage Compare the last two runs of this PR. Separate time waiting for a runner from time waiting inside the build.
$release-readiness Check the exact builds selected for internal testing on both platforms. Leave the drafts unchanged.
```

CI triage includes an optional offline [timing helper](skills/ci-triage/scripts/job_times.py). Feed it the GitHub Actions jobs response from one attempt. For a final check, pass every prerequisite by its exact job name. The result reports seconds, and missing timestamps produce `null`. Run from the repository root with a local export.

```sh
python3 skills/ci-triage/scripts/job_times.py --gate "PR checks" --needs "build" --needs "test" < jobs.json
```

## Try cloud workers

Use `cloud-runners` alone or with any workflow or team. Request cloud execution explicitly. The lead sends eligible work to the assigned provider’s cloud where permitted, keeps local-only work on the host and reports blocked assignments. This skill adds instructions and an offline macOS timing report. It does not configure T3 providers, start a service or change your billing settings.

```text
$cloud-runners Compare Codex Cloud and local Codex on the same synthetic Python test without a repository. Use the same model and effort. Report elapsed time, local CPU seconds and peak RSS.
```

```text
$feature-team Use cloud runners wherever possible for independent backend tests and review. Keep device checks local. Do not push or open a PR.
```

## Start a team

Connect **Codex**, **Claude Code** and **Antigravity** in T3 Code and enable delegation. Check that Antigravity offers **Gemini 4 Neon** (`gemini-4-neon`). **Orchestrator (Neon)** is a separate target. The installer leaves credentials, model defaults and other skills alone.

Choose the lead model and thinking level below when you open a thread. Type `$` in the composer to pick a skill. If the picker is stale, restart the client.

| Lead | Choose it for |
| --- | --- |
| **GPT-6.3 Astra · High** | The default. Backend-heavy work, contracts and long integration |
| **Claude Opus 5.6 · High** | UI-heavy work, or when the GPT plan is running low |
| **Gemini 4 Neon · Extra High** | Short coordination runs. It delegates all code, but leading uses the smallest plan fastest |

**[Research Team](skills/research-team/SKILL.md)** investigates without edits. One seat checks the key assumption using another source or method. For the example below, it could calculate the largest encoded receipt from sample inputs and compare it with the proposed size limit.

```text
$research-team Compare two ways to share an offline receipt. Trace the existing code, check privacy and size limits, and give me a feature handoff. No edits.
```

**[Feature Team](skills/feature-team/SKILL.md)** turns failure cases into regression tests, verifies behavior and gets independent review. Include the research handoff if you start a new thread.

- **UI changes come with pictures.** The lead posts before and after screenshots of every changed platform in the chat, so you can confirm the result from your phone. It says which picture is missing and why if an app cannot be opened. Pictures are saved in `~/.agents/pictures/`, which you can clear at any time.
- **Small changes use a small team.** One visual property, some text or one setting gets an author and one fresh reviewer, unless it affects logic, data, contracts, security or shared styles.
- **"Finish and merge" covers everything up to the merged PR**, even in your first message. Deploying and releasing always need a separate request.
- **Minor findings never start another review round.** They are fixed or listed. Blocking fixes and later code changes, such as a CI fix, are reviewed again.

```text
$feature-team Add offline receipt sharing via QR code. Test a round trip without network access, malformed codes and oversized receipts. Keep changes local.
```

**[Opus + Neon Team](skills/opus-neon-team/SKILL.md)** handles a change or a question with Opus in charge. Start it from a **Claude** thread. In other threads it stops and asks you to switch.

```text
$opus-neon-team Add CSV export with an API endpoint and a button in the UI. Test empty results, quoting and formula injection. Keep changes local.
```

### Who does what

Each seat uses the model and thinking level listed here. For Codex seats, use **High** for Astra and **Extra High** for Sol.

| Name | Model | Thinking level | Model ID |
| --- | --- | --- | --- |
| Astra | GPT-6.3 Astra | High | `gpt-6.3-astra` |
| Sol | GPT-6.2 Sol | Extra High | `gpt-6.2-sol` |
| Opus | Claude Opus 5.6 | High | `claude-opus-5-6` |
| Neon | Gemini 4 Neon | Extra High | `gemini-4-neon` |

| Feature seat | Codex thread | Claude thread | Antigravity thread |
| --- | --- | --- | --- |
| Lead and integration | Astra | Opus | Neon |
| Discovery and architecture | Sol | Opus | Opus |
| Failure cases | Neon | Neon | Sol |
| Backend and logic | Astra | Opus | Astra |
| UI | Opus | Opus | Opus |
| QA | Sol | Sol | Sol |
| Backend review | Opus | Astra | Opus |
| UI review | Sol | Sol | Sol |

| Research seat | Codex thread | Claude thread | Antigravity thread |
| --- | --- | --- | --- |
| Lead and decision | Astra | Opus | Neon |
| Primary evidence | Sol | Opus | Opus |
| Independent evidence | Neon | Neon | Astra |
| QA | Opus | Sol | Sol |
| Final review | Opus | Astra | Sol |

| Opus + Neon seat | Claude thread |
| --- | --- |
| Lead and integration | Opus |
| Discovery | Opus |
| Failure cases | Neon |
| Backend, logic and UI | Opus |
| QA | Opus |
| Final review | Neon |
| Fix check | Opus |

In `opus-neon-team`, Neon gets two tasks per run. It proposes failure cases before editing and reviews the whole diff at the end. A fresh Opus session checks any fixes. If Neon is unavailable, Opus covers its seat and reports that the cross-family check did not happen. The rest of this section describes the two larger teams.

The lead's plan does the most work. A Codex thread keeps the lead, discovery and backend on GPT. A Claude thread keeps discovery and all code on Claude. Extra investigation, fixes and reruns also go to the lead's provider. An Antigravity thread splits the heavy work between GPT and Claude to protect the smaller Google plan.

A model from another family always reviews the author's work. Neon gets one focused task per run unless it leads.

Name any provider limits in your request. The lead reports gaps and continues with the available team. It needs your permission to substitute a model or lower the thinking level. If Claude runs out, it can offer Claude Opus 5.5 at High through Antigravity. The active lead cannot switch itself mid-turn. QA and review use separate sessions. Their read-only instructions are behavioral rules, so use appropriate project permissions.

### Outside T3 Code

In a plain terminal session, start with `$feature-team` in Codex or `/feature-team` in Claude Code. The lead writes all the code and calls the other models through the signed-in `codex`, `agy` and `claude` commands. These seats only report. T3 Code is the better setup because it shows each child, supports isolated authors and wakes the lead when work finishes.

## Update or recover

For changes to the catalog, edit the copies under `skills/` and open a pull request. To update an installed copy, download a fresh ZIP or run `git pull --ff-only` in a clean checkout on `main`. Preview the new files from that folder. Substitute `py -3` for `python3` on Windows.

```sh
python3 install.py --dry-run
```

After reviewing any folder marked `Different`, run

```sh
python3 install.py --replace
python3 install.py --check
```

Replacement moves each changed skill's **whole previous folder** into a printed `skill-backups/<timestamp>-<id>/` directory beside that app's `skills/` folder. The installer copies `SKILL.md` for each skill, `scripts/job_times.py` for CI triage, `scripts/compare.py` for cloud runners and `agents/openai.yaml` for Codex. To restore, move the installed folder aside and copy its saved folder back into the same `skills/` folder. Leave the other folders untouched.

## Maintain the setup

- Add a skill with the same two files under `skills/<name>/` and register its name in `SKILLS` in [install.py](install.py). Register any required helper paths in `RESOURCES` and test the files installed for each app.
- Change a model or seat in every skill that uses it, this README and the tests. The tests reject a skill whose reviewer shares the author's model family or whose routing differs from the other skill. `opus-neon-team` has its own seats and must use the same Opus and Neon targets.
- Keep account settings, credentials and machine-specific paths outside the repository.
- Run `python3 -m unittest discover -s tests -v` to exercise installation and recovery in disposable homes. Use `python3 install.py --home "./test home" --dry-run` to preview another destination.
