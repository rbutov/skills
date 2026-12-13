"""Exercise the installer using disposable home directories and a local checkout."""

from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

# Support unittest discovery from both the checkout and its parent.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import install


class InstallTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.cwd = Path(temp.name)
        self.home = self.cwd / "New PC"
        self.skills = self.home / ".agents" / "skills"
        self.backups = self.home / ".agents" / "skill-backups"
        self.research = self.skills / "research-team"
        self.feature = self.skills / "feature-team"

    def run_script(self, *args, status=0):
        result = subprocess.run(
            [sys.executable, str(Path(install.__file__)), "--home", str(self.home), *args],
            cwd=self.cwd, capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, status, result.stdout + result.stderr)
        return result.stdout + result.stderr

    def test_preview_and_check_never_write(self):
        self.run_script("--dry-run")
        self.run_script("--check", status=1)
        self.assertFalse(self.home.exists())

    def test_fresh_install_and_rerun_from_unrelated_directory(self):
        self.run_script()
        self.assertEqual(sorted(p.name for p in self.skills.iterdir()), ["feature-team", "research-team"])
        for folder in (self.feature, self.research):
            for name in ("SKILL.md", "agents/openai.yaml"):
                source = install.SOURCE / folder.name / name
                self.assertEqual((folder / name).read_bytes(), source.read_bytes())
        self.run_script("--check")
        self.run_script()
        self.run_script("--replace")
        self.assertFalse(self.backups.exists())

    def test_conflict_blocks_both_then_replace_preserves_original(self):
        self.research.mkdir(parents=True)
        (self.research / "SKILL.md").write_bytes(b"local customization")
        (self.research / "notes").write_bytes(b"keep this too")
        other = self.skills / "unrelated"
        other.mkdir()
        (other / "keep").touch()
        self.run_script("--check", status=1)
        self.assertIn("--replace", self.run_script(status=1))
        self.assertFalse(self.feature.exists())
        self.assertFalse(self.backups.exists())
        self.run_script("--replace")
        self.run_script("--check")
        backup, = self.backups.iterdir()
        self.assertEqual((backup / "research-team/SKILL.md").read_bytes(), b"local customization")
        self.assertEqual((backup / "research-team/notes").read_bytes(), b"keep this too")
        self.assertFalse((backup / "feature-team").exists())
        self.assertTrue((other / "keep").exists())

    def test_refuse_unrelated_folder_even_with_replace(self):
        self.research.mkdir(parents=True)
        (self.research / "notes").touch()
        self.run_script("--replace", status=1)
        self.assertFalse(self.feature.exists())
        self.assertTrue((self.research / "notes").exists())

    def test_refuse_links_even_with_replace(self):
        self.skills.mkdir(parents=True)
        external = self.cwd / "external"
        external.mkdir()
        try:
            self.research.symlink_to(external, target_is_directory=True)
        except OSError as exc:
            self.skipTest(f"Symlinks unavailable: {exc}")
        self.run_script("--replace", status=1)
        self.assertFalse(self.feature.exists())
        self.assertEqual(list(external.iterdir()), [])

    def test_only_managed_files_are_installed(self):
        source = self.cwd / "skills"
        shutil.copytree(install.SOURCE, source)
        (source / "research-team/private-notes").write_bytes(b"local")
        with mock.patch.object(install, "SOURCE", source), mock.patch("builtins.print"):
            install.apply(self.home, install.plan_install(self.home))
        self.assertFalse((self.research / "private-notes").exists())
        self.run_script("--check")

    def test_detect_concurrent_edits_before_replacing(self):
        self.run_script()
        file = self.research / "SKILL.md"
        file.write_bytes(b"old")
        with mock.patch("builtins.print"):
            changes = install.plan_install(self.home)
            file.write_bytes(b"newer")
            with self.assertRaisesRegex(ValueError, "Changed during installation"):
                install.apply(self.home, changes)
        self.assertEqual(file.read_bytes(), b"newer")

    def test_rollback_if_second_swap_fails(self):
        self.run_script()
        for skill in (self.feature, self.research):
            (skill / "SKILL.md").write_bytes(b"previous")
        with mock.patch("builtins.print"):
            changes = install.plan_install(self.home)
            original = Path.rename

            def fail_last_swap(path, destination):
                if destination == self.research and path.parent.name.startswith(".install-"):
                    raise OSError("simulated failure")
                return original(path, destination)

            with mock.patch.object(Path, "rename", fail_last_swap):
                with self.assertRaisesRegex(OSError, "simulated failure"):
                    install.apply(self.home, changes)
        for skill in (self.feature, self.research):
            self.assertEqual((skill / "SKILL.md").read_bytes(), b"previous")


if __name__ == "__main__":
    unittest.main()
