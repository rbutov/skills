#!/usr/bin/env python3
"""Install the selected personal Codex skills with Python 3.9+ and no dependencies."""

import argparse
from datetime import datetime
from pathlib import Path
import stat
import sys
import tempfile


SOURCE = Path(__file__).resolve().parent / "skills"
SKILLS = ("feature-team", "research-team")
FILES = ("SKILL.md", "agents/openai.yaml")


def check_path(path):
    """Refuse links, including Windows junctions and dangling symlinks."""
    try:
        info = path.lstat()
    except FileNotFoundError:
        return
    attributes = getattr(info, "st_file_attributes", 0)
    if stat.S_ISLNK(info.st_mode) or attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT:
        raise ValueError(f"Refusing to follow a link or junction at {path}")


def read_skill(root, *, source=False):
    """Read only the managed files. Preserve extra local files in the backup."""
    check_path(root)
    if not source and not root.exists():
        return None
    if not root.is_dir():
        raise ValueError(f"Expected a skill directory at {root}")
    files = {}
    for name in FILES:
        path = root / name
        check_path(path.parent)
        check_path(path)
        if not source and name == "agents/openai.yaml" and not path.exists():
            continue
        if not path.is_file():
            raise ValueError(f"Expected a regular file at {path}")
        files[name] = path.read_bytes()
        if source and not files[name].strip():
            raise ValueError(f"Empty source file: {path}")
    return files


def plan_install(home):
    agents = home / ".agents"
    base = agents / "skills"
    check_path(agents)
    check_path(base)
    check_path(SOURCE)
    changes = {}
    for name in SKILLS:
        target = base / name
        desired = read_skill(SOURCE / name, source=True)
        existing = read_skill(target)
        if existing == desired:
            print(f"Up to date   {target}")
            continue
        print(f"{'Replace' if existing is not None else 'Install':12} {target}")
        changes[target] = (existing, desired)
    return changes


def apply(home, changes):
    agents = home / ".agents"
    backups = agents / "work-setup-backups"
    backup = None
    if any(old is not None for old, _ in changes.values()):
        check_path(backups)
        backups.mkdir(parents=True, exist_ok=True)
        prefix = datetime.now().strftime("%Y%m%d-%H%M%S-")
        backup = Path(tempfile.mkdtemp(prefix=prefix, dir=backups))
        print(f"Backup       {backup}", flush=True)

    (agents / "skills").mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=agents, prefix=".install-") as tmp:
        stage = Path(tmp)
        for target, (_, files) in changes.items():
            folder = stage / target.name
            for name, data in files.items():
                path = folder / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(data)

        # Keep prior folders intact. Roll back completed moves in reverse order.
        moves = []
        try:
            for target, (old, _) in changes.items():
                if read_skill(target) != old:
                    raise ValueError(f"Changed during installation: {target}")
                if old is not None:
                    saved = target.rename(backup / target.name)
                    moves.append((saved, target))
                staged = stage / target.name
                staged.rename(target)
                moves.append((target, staged))
        except (OSError, ValueError, KeyboardInterrupt):
            for current, original in reversed(moves):
                current.rename(original)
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
    if args.check:
        return int(bool(changes))
    if args.dry_run or not changes:
        return 0
    if not args.replace and any(old is not None for old, _ in changes.values()):
        raise ValueError("Local skills differ. No changes made. Review them before using --replace.")
    apply(home, changes)
    print(f"Installed {len(changes)} skill(s). Open a fresh Codex or T3 Code thread.")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError) as error:
        sys.exit(f"Install failed: {error}")
