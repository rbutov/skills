# Team skills

Install two personal skills for Codex-led T3 Code threads. The installer copies the skill prompts and picker metadata into `~/.agents/skills/`. It runs offline with Python 3.9+ and needs no packages or administrator access.

| Skill | Use it when | Result |
| --- | --- | --- |
| [`$research-team`](skills/research-team/SKILL.md) | You need evidence before choosing a direction | Reviewed recommendation and optional handoff |
| [`$feature-team`](skills/feature-team/SKILL.md) | The scope is clear and implementation is authorized | Integrated change, test evidence and review findings |

For a complete laptop setup, clone [dotfiles](https://github.com/rbutov/dotfiles) beside this checkout and follow the [laptop setup instructions](https://github.com/rbutov/dotfiles#readme). To install just the team skills, follow the standalone instructions below.

## Standalone install

Both repositories are public. Install with Python 3.9 or newer. No GitHub account, token or GitHub CLI is needed.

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

The check verifies the two installed files per skill against this checkout. It exits with code 1 if they are missing or different. Rerunning the installer leaves matching files alone.

## Start a team

Set up T3 Code, Codex and Claude Code separately. Sign in to both providers and enable delegation in T3 Code where available. Start a fresh **Codex** thread with **GPT-6.3 Astra · Extra High** and type `$` to find the skills. If the picker is stale, restart the client. The installer leaves credentials, model defaults and other skills alone.

**[Research Team](skills/research-team/SKILL.md)** investigates without edits. It checks primary evidence, challenges assumptions and returns a decision with any remaining uncertainty.

```text
$research-team Compare two ways to share an offline receipt. Trace the existing code, check privacy and size limits, and give me a feature handoff. No edits.
```

**[Feature Team](skills/feature-team/SKILL.md)** implements the request, verifies behavior and gets independent review of the integrated change. Provide the handoff if you start a new thread.

```text
$feature-team Add offline receipt sharing via QR code. Test a round trip without network access, malformed codes and oversized receipts. Keep changes local.
```

### Personal model choices

| Model | Effort | Research | Feature development |
| --- | --- | --- | --- |
| GPT-6.3 Astra | Extra High | Lead, verify and synthesize | Lead, backend, contracts, integration and final checks |
| Claude Opus 5.5 | High | Codebase, architecture and primary sources | Discovery, architecture, UI and fresh backend review |
| GPT-6.2 Sol | Extra High | Challenge the evidence and review the decision | Report-only QA and fresh UI review |

These are personal preferences. Each skill checks T3's available targets and requests the effort on every delegate call. Availability depends on the current providers and accounts. A skill cannot change the active lead mid-turn. Missing access or unsupported settings must be reported. QA and review are separate sessions. Their read-only instructions are behavioral rules, so use appropriate project permissions.

## Update or recover

For changes to the catalog, edit the copies under `skills/` and open a pull request. To update an installed copy, download a fresh ZIP or run `git pull --ff-only` in a clean checkout on `main`. Preview the new files from that folder. Substitute `py -3` for `python3` on Windows.

```sh
python3 install.py --dry-run
```

If a managed file differs, a normal install stops before changing either skill. After reviewing the differences, run

```sh
python3 install.py --replace
python3 install.py --check
```

Replacement moves each changed skill's **whole previous folder** into the printed `~/.agents/skill-backups/<timestamp>-<id>/` directory. Only `SKILL.md` and `agents/openai.yaml` are installed from the repository. To restore, move the corresponding installed folder aside and copy its saved folder back into `~/.agents/skills/`. Leave the other folders untouched.

## Maintain the setup

- Add a skill with the same two files under `skills/<name>/` and register its name in `SKILLS` in [install.py](install.py). Update the expected list in the tests.
- Keep account settings, credentials and machine-specific paths outside the repository.
- Run `python3 -m unittest discover -s tests -v` to exercise installation and recovery in disposable homes. Use `python3 install.py --home "./test home" --dry-run` to preview another destination.
