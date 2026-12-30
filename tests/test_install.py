"""Exercise the installer using disposable home directories and a local checkout."""

from pathlib import Path
import runpy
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
        count = len(install.SKILLS) * len(install.TARGETS)
        self.assertIn(f"Nothing written. {count} skill folder(s)", self.run_script("--dry-run"))
        self.assertIn(f"{count} skill folder(s) missing or different", self.run_script("--check", status=1))
        self.assertFalse(self.home.exists())

    def test_fresh_install_and_rerun_from_unrelated_directory(self):
        self.run_script()
        for app, names in install.TARGETS.items():
            skills = self.home / app / "skills"
            self.assertEqual(sorted(p.name for p in skills.iterdir()), sorted(install.SKILLS))
            for skill in install.SKILLS:
                found = {p.relative_to(skills / skill).as_posix() for p in (skills / skill).rglob("*") if p.is_file()}
                expected = set(names)
                if skill == "ci-triage":
                    expected.add("scripts/job_times.py")
                if skill == "cloud-runners":
                    expected.add("scripts/compare.py")
                self.assertEqual(found, expected)
                for name in expected:
                    self.assertEqual((skills / skill / name).read_bytes(), (install.SOURCE / skill / name).read_bytes())
        for args in (["--check"], ["--dry-run"], [], ["--replace"]):
            self.assertIn("All skill folders match", self.run_script(*args))
        self.assertFalse(self.backups.exists())

    def test_conflict_blocks_both_then_replace_preserves_original(self):
        self.research.mkdir(parents=True)
        (self.research / "SKILL.md").write_bytes(b"local customization")
        (self.research / "notes").write_bytes(b"keep this too")
        other = self.skills / "unrelated"
        other.mkdir()
        (other / "keep").touch()
        self.run_script("--check", status=1)
        self.assertIn("--replace", self.run_script("--dry-run"))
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

    def test_conflict_in_one_app_blocks_all_and_backs_up_beside_it(self):
        claude = self.home / ".claude"
        local = claude / "skills/feature-team/SKILL.md"
        local.parent.mkdir(parents=True)
        local.write_bytes(b"mine")
        self.run_script(status=1)
        self.assertFalse(self.skills.exists())
        self.run_script("--replace")
        self.run_script("--check")
        backup, = (claude / "skill-backups").iterdir()
        self.assertEqual((backup / "feature-team/SKILL.md").read_bytes(), b"mine")
        self.assertFalse(self.backups.exists())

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
            install.apply(install.plan_install(self.home))
        self.assertFalse((self.research / "private-notes").exists())
        self.run_script("--check")

    def test_repair_missing_helper_and_preserve_local_edits(self):
        self.run_script()
        helper = self.skills / "ci-triage/scripts/job_times.py"
        original = helper.read_bytes()
        helper.unlink()
        self.run_script("--check", status=1)
        self.run_script("--replace")
        self.assertEqual(helper.read_bytes(), original)
        helper.write_bytes(b"local edit")
        self.run_script(status=1)
        self.assertEqual(helper.read_bytes(), b"local edit")
        self.run_script("--replace")
        self.assertEqual(helper.read_bytes(), original)
        saved, = self.backups.glob("*/ci-triage/scripts/job_times.py")
        self.assertEqual(saved.read_bytes(), b"local edit")

    def test_detect_concurrent_edits_before_replacing(self):
        self.run_script()
        file = self.research / "SKILL.md"
        file.write_bytes(b"old")
        with mock.patch("builtins.print"):
            changes = install.plan_install(self.home)
            file.write_bytes(b"newer")
            with self.assertRaisesRegex(ValueError, "Changed during installation"):
                install.apply(changes)
        self.assertEqual(file.read_bytes(), b"newer")

    def test_rollback_across_apps_if_last_swap_fails(self):
        self.run_script()
        installed = [self.home / app / "skills" / name for app in install.TARGETS for name in install.SKILLS]
        for skill in installed:
            (skill / "SKILL.md").write_bytes(b"previous")
        with mock.patch("builtins.print"):
            changes = install.plan_install(self.home)
            original = Path.rename

            def fail_last_swap(path, destination):
                if destination == installed[-1] and path.parent.name.startswith(".install-"):
                    raise OSError("simulated failure")
                return original(path, destination)

            with mock.patch.object(Path, "rename", fail_last_swap):
                with self.assertRaisesRegex(OSError, "simulated failure"):
                    install.apply(changes)
        for skill in installed:
            self.assertEqual((skill / "SKILL.md").read_bytes(), b"previous")

    def customized_install(self):
        """Install, customize every copy and return the folders with the planned changes."""
        self.run_script()
        installed = [self.home / app / "skills" / name for app in install.TARGETS for name in install.SKILLS]
        for skill in installed:
            (skill / "SKILL.md").write_bytes(b"previous")
        with mock.patch("builtins.print"):
            return installed, install.plan_install(self.home)

    def test_interrupt_right_after_a_rename_is_rolled_back(self):
        installed, changes = self.customized_install()
        original = Path.rename
        for interrupted in ("skill-backups", "skills"):
            def rename(path, destination):
                result = original(path, destination)
                parents = {parent.name for parent in destination.parents}
                if not stopped and destination.name == "research-team" and interrupted in parents:
                    stopped.append(True)
                    raise KeyboardInterrupt
                return result

            stopped = []
            with self.subTest(interrupted=interrupted), mock.patch("builtins.print"):
                with mock.patch.object(Path, "rename", rename), self.assertRaises(KeyboardInterrupt):
                    install.apply(changes)
                for skill in installed:
                    self.assertEqual((skill / "SKILL.md").read_bytes(), b"previous")

    def test_interrupt_exits_without_a_traceback(self):
        argv = [install.__file__, "--home", str(self.home)]
        with mock.patch.object(sys, "argv", argv), mock.patch.object(Path, "lstat", side_effect=KeyboardInterrupt), \
                mock.patch("sys.stderr") as stderr, self.assertRaises(SystemExit) as stopped:
            runpy.run_path(install.__file__, run_name="__main__")
        self.assertEqual(stopped.exception.code, 130)
        output = "".join(call.args[0] for call in stderr.write.call_args_list)
        self.assertIn("Install cancelled", output)
        self.assertNotIn("Traceback", output)

    def test_one_failed_undo_does_not_strand_the_other_apps(self):
        installed, changes = self.customized_install()
        original = Path.rename

        def rename(path, destination):
            staged = path.parent.name.startswith(".install-")
            restoring = "skill-backups" in {parent.name for parent in path.parents}
            if destination == installed[-1] and (staged or restoring):
                raise OSError("simulated failure")
            return original(path, destination)

        with mock.patch("builtins.print"), mock.patch.object(Path, "rename", rename):
            with self.assertRaisesRegex(OSError, "simulated failure"):
                install.apply(changes)
        for skill in installed[:-1]:
            self.assertEqual((skill / "SKILL.md").read_bytes(), b"previous")


if __name__ == "__main__":
    unittest.main()
