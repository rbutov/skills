# Team skills

Install two personal skills for Codex-led T3 Code threads. The installer copies the skill prompts and picker metadata into `~/.agents/skills/`. It runs offline with Python 3.9+ and needs no packages or administrator access.

| Skill | Use it when | Result |
| --- | --- | --- |
| [`$research-team`](skills/research-team/SKILL.md) | You need evidence before choosing a direction | Reviewed recommendation and optional handoff |
| [`$feature-team`](skills/feature-team/SKILL.md) | The scope is clear and implementation is authorized | Integrated change, test evidence and review findings |

For a complete laptop setup, clone [dotfiles](https://github.com/rbutov/dotfiles) beside this checkout and follow the [laptop setup instructions](https://github.com/rbutov/dotfiles#readme). To install just the team skills, follow the standalone instructions below.

## Standalone install

Clone this private repository with an authenticated GitHub CLI. Run `gh auth login` first if needed. You can also download and extract the repository ZIP and open a terminal in the extracted folder.

```sh
mkdir -p "$HOME/code"
cd "$HOME/code" || exit
[ -d skills/.git ] || gh repo clone rbutov/skills
cd skills
```

On macOS or Linux run

```sh
python3 install.py
python3 install.py --check
```

On Windows, clone once with `gh repo clone rbutov/skills` if needed. In PowerShell, from the skills folder run

```powershell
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

Edit the copies under `skills/` and commit the intended changes. On another computer, from this repository, run the following commands. Substitute `py -3` for `python3` on Windows.

```sh
git pull --ff-only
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
