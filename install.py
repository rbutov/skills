#!/usr/bin/env python3
"""Install the personal development skills for Codex, Claude Code and Antigravity with Python 3.9+ and no dependencies."""

import argparse
from contextlib import ExitStack
from datetime import datetime
from pathlib import Path
import stat
import sys
import tempfile


SOURCE = Path(__file__).resolve().parent / "skills"
SKILLS = (
    "ci-triage", "cloud-runners", "feature-team", "maintenance-fix", "opus-neon-team",
    "project-kickoff", "release-readiness", "research-team", "ui-polish",
)
# Only explicitly listed resources travel with a skill, including on replacement.
RESOURCES = {
    "ci-triage": ("scripts/job_times.py",),
    "cloud-runners": ("scripts/compare.py",),
}
FILES = ("SKILL.md", "agents/openai.yaml")
# Each app reads its own folder. Only Codex uses the picker metadata.
TARGETS = {
    ".agents": FILES,
    ".claude": FILES[:1],
    ".gemini/config": FILES[:1],
}


def check_path(path):
    """Refuse links, including Windows junctions and dangling symlinks."""
    try:
        info = path.lstat()
    except FileNotFoundError:
        return
    attributes = getattr(info, "st_file_attributes", 0)
    if stat.S_ISLNK(info.st_mode) or attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT:
        raise ValueError(f"Refusing to follow a link or junction at {path}")


def read_skill(root, names=FILES, *, source=False):
    """Read only the managed files. Preserve extra local files in the backup."""
    check_path(root)
    if not source and not root.exists():
        return None
    if not root.is_dir():
        raise ValueError(f"Expected a skill directory at {root}")
    files = {}
    for name in names:
        path = root / name
        check_path(path.parent)
        check_path(path)
        if not source and name != "SKILL.md" and not path.exists():
            continue
        if not path.is_file():
            raise ValueError(f"Expected a regular file at {path}")
        files[name] = path.read_bytes()
        if source and not files[name].strip():
            raise ValueError(f"Empty source file: {path}")
    return files


def plan_install(home):
    """Map each app folder to its differing skills. Never write."""
    check_path(SOURCE)
    changes = {}
    for app, names in TARGETS.items():
        root = home / app
        base = root / "skills"
        for path in (root.parent, root, base):
            if path != home:
                check_path(path)
        for name in SKILLS:
            target = base / name
            managed = names + RESOURCES.get(name, ())
            desired = read_skill(SOURCE / name, managed, source=True)
            existing = read_skill(target, managed)
            if existing == desired:
                print(f"Up to date   {target}")
                continue
            print(f"{'Different' if existing is not None else 'Missing':12} {target}")
            changes.setdefault(root, {})[target] = (existing, desired)
    return changes


def backup_folder(root, skills):
    """Keep backups beside the skills they came from, outside the scanned folder."""
    if all(old is None for old, _ in skills.values()):
        return None
    backups = root / "skill-backups"
    check_path(backups)
    backups.mkdir(parents=True, exist_ok=True)
    prefix = datetime.now().strftime("%Y%m%d-%H%M%S-")
    backup = Path(tempfile.mkdtemp(prefix=prefix, dir=backups))
    print(f"Backup       {backup}", flush=True)
    return backup


def apply(changes):
    """Stage every app first, then swap. Undo all completed swaps if one fails."""
    with ExitStack() as stages:
        swaps = []
        for root, skills in changes.items():
            backup = backup_folder(root, skills)
            (root / "skills").mkdir(parents=True, exist_ok=True)
            stage = Path(stages.enter_context(tempfile.TemporaryDirectory(dir=root, prefix=".install-")))
            for target, (old, files) in skills.items():
                staged = stage / target.name
                for name, data in files.items():
                    path = staged / name
                    path.parent.mkdir(parents=True, exist_ok=True)
                    path.write_bytes(data)
                swaps.append((target, old, tuple(files), staged, backup))

        moves = []
        try:
            for target, old, names, staged, backup in swaps:
                if read_skill(target, names) != old:
                    raise ValueError(f"Changed during installation: {target}")
                if old is not None:
                    # Record each move first so an interrupt cannot hide a completed one.
                    moves.append((backup / target.name, target))
                    target.rename(backup / target.name)
                moves.append((target, staged))
                staged.rename(target)
        except (OSError, ValueError, KeyboardInterrupt):
            for current, original in reversed(moves):
                try:
                    if current.exists() and not original.exists():
                        current.rename(original)
                except OSError as error:
                    print(f"Could not restore {original} from {current}: {error}", file=sys.stderr)
            raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--home", type=Path, default=Path.home(), help="override the user home directory")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--dry-run", action="store_true", help="preview changes without writing")
    mode.add_argument("--check", action="store_true", help="exit 1 if installed skills differ")
    mode.add_argument("--replace", action="store_true", help="back up and replace differing skills")
    args = parser.parse_args()
    home = args.home.expanduser().absolute()
    changes = plan_install(home)
    count = sum(map(len, changes.values()))
    differs = any(old is not None for skills in changes.values() for old, _ in skills.values())
    if not changes:
        print("All skill folders match this checkout.")
        return 0
    if args.check:
        print(f"{count} skill folder(s) missing or different.")
        return 1
    if args.dry_run:
        hint = " Review the different folders, then use --replace to back them up and update." if differs else ""
        print(f"Dry run. Nothing written. {count} skill folder(s) to install or update.{hint}")
        return 0
    if differs and not args.replace:
        raise ValueError("Local skills differ. No changes made. Review them before using --replace.")
    apply(changes)
    print(f"Installed {count} skill folder(s). Open a fresh thread in T3 Code.")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError) as error:
        sys.exit(f"Install failed: {error}")
    except KeyboardInterrupt:
        print("Install cancelled. Run with --check to see the current state.", file=sys.stderr)
        sys.exit(130)
