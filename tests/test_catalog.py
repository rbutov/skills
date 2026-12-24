"""Protect the team routing contract and make newly added skills discoverable."""

import json
import re
import shlex
from pathlib import Path
import sys
import unittest

# Support unittest discovery from both the checkout and its parent.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import install


# These two put all three providers on one team and share their routing text.
TEAMS = ("feature-team", "research-team")
FAMILY = {"Astra": "GPT", "Sol": "GPT", "Opus": "Claude", "Neon": "Gemini"}


def skill_text(name):
    return (install.SOURCE / name / "SKILL.md").read_text(encoding="utf-8")


def seats(name):
    """Return {thread: {seat: model}} from the skill's seat table."""
    table = re.search(r"^\| Seat \|.*?(?=\n\n)", skill_text(name), re.M | re.S).group()
    rows = [[cell.strip() for cell in row.strip("|").split("|")] for row in table.splitlines()]
    return {thread: {row[0]: row[i].split(",")[0] for row in rows[2:]}
            for i, thread in enumerate(rows[0]) if i}


class CatalogTests(unittest.TestCase):
    def test_catalog_matches_installer(self):
        catalog = {path.parent.name for path in install.SOURCE.glob("*/SKILL.md")}
        self.assertEqual(catalog, set(install.SKILLS))
        for name in catalog:
            folder = install.SOURCE / name
            front = (folder / "SKILL.md").read_text(encoding="utf-8").split("---", 2)[1]
            self.assertIn("name: " + name, front.splitlines())
            metadata = (folder / "agents/openai.yaml").read_text(encoding="utf-8")
            self.assertIn("$" + name, metadata)

    def test_team_targets(self):
        expected = {
            "gpt-6.3-astra": ("GPT-6.3 Astra", "High", "codex", {"reasoningEffort": "high"}),
            "gpt-6.2-sol": ("GPT-6.2 Sol", "Extra High", "codex", {"reasoningEffort": "xhigh"}),
            "claude-opus-5-6": ("Claude Opus 5.6", "High", "claudeAgent", {"effort": "high"}),
            "gemini-4-neon": ("Gemini 4 Neon", "Extra High", "antigravity", {"thought_level": "xhigh"}),
        }
        for skill in TEAMS:
            with self.subTest(skill=skill):
                text = skill_text(skill)
                routes = {}
                for row in text.splitlines():
                    if not row.startswith("|") or "`{" not in row:
                        continue
                    fields = [s.strip(" `") for s in row.strip("|").split("|")]
                    name, effort, provider, model, settings = fields
                    self.assertNotIn(model, routes)
                    routes[model] = (name, effort, provider, json.loads(settings))
                self.assertEqual(routes, expected)

                # Each Codex seat needs its own model and effort outside T3.
                commands = [shlex.split(line) for line in text.splitlines() if line.startswith("codex exec ")]
                actual = [(args[args.index("-m") + 1], args[args.index("-c") + 1]) for args in commands]
                self.assertCountEqual(actual, [
                    (model, f'model_reasoning_effort="{options["reasoningEffort"]}"')
                    for model, (_, _, provider, options) in routes.items() if provider == "codex"
                ])

    def test_every_provider_can_lead_with_independent_review(self):
        leads = {"Codex thread": "Astra", "Claude thread": "Opus", "Antigravity thread": "Neon"}
        # Reviewed seat, then the seat that reviews it.
        reviews = {
            "feature-team": [("Backend and logic", "Backend review"), ("UI", "UI review")],
            "research-team": [("Lead and decision", "Final review")],
        }
        for skill, pairs in reviews.items():
            table = seats(skill)
            self.assertEqual({thread: next(iter(cast.values())) for thread, cast in table.items()}, leads)
            for thread, cast in table.items():
                with self.subTest(skill=skill, thread=thread):
                    self.assertEqual({FAMILY[model] for model in cast.values()}, set(FAMILY.values()))
                    for author, reviewer in pairs:
                        self.assertNotEqual(FAMILY[cast[author]], FAMILY[cast[reviewer]])

    def test_lead_provider_carries_the_most_work(self):
        # Neon is exempt because it runs on the smallest plan.
        for skill, digging in (("feature-team", "Discovery and architecture"), ("research-team", "Primary evidence")):
            for thread, family in (("Codex thread", "GPT"), ("Claude thread", "Claude")):
                with self.subTest(skill=skill, thread=thread):
                    cast = seats(skill)[thread]
                    self.assertEqual(FAMILY[cast[digging]], family)
                    work = [FAMILY[model] for model in cast.values()]
                    self.assertEqual(work.count(family), max(map(work.count, FAMILY.values())))
                    self.assertEqual(work.count("Gemini"), 1)

    def test_readme_shows_the_same_seats(self):
        rows = (install.SOURCE.parent / "README.md").read_text(encoding="utf-8").splitlines()
        for skill in TEAMS:
            table = seats(skill)
            for seat in next(iter(table.values())):
                self.assertIn("| " + " | ".join([seat, *(cast[seat] for cast in table.values())]) + " |", rows)

    def test_readme_shows_the_same_models(self):
        readme = (install.SOURCE.parent / "README.md").read_text(encoding="utf-8")
        table = re.search(r"^\| Name \| Model \|.*?(?=\n\n)", readme, re.M | re.S).group()
        self.assertEqual(table.splitlines()[0], "| Name | Model | Thinking level | Model ID |")
        for skill in TEAMS:
            models = re.findall(r"^\| ([^|]+) \| ([^|]+) \| `[^`]+` \| (`[^`]+`) \| `\{", skill_text(skill), re.M)
            expected = [f"| {next(n for n in FAMILY if n in model)} | {model} | {effort} | {model_id} |"
                        for model, effort, model_id in models]
            self.assertEqual(table.splitlines()[2:], expected)
            leads = {next(iter(cast.values())) for cast in seats(skill).values()}
            for model, effort, _ in models:
                if any(lead in model for lead in leads):
                    self.assertIn(f"| **{model} · {effort}** |", readme)

    def test_opus_neon_team_keeps_work_on_opus(self):
        text = skill_text("opus-neon-team")
        table = re.search(r"^\| Seat \|.*?(?=\n\n)", text, re.M | re.S).group()
        rows = [[cell.strip() for cell in row.strip("|").split("|")] for row in table.splitlines()[2:]]
        cast = {row[0]: row[1] for row in rows}
        self.assertEqual({seat for seat, model in cast.items() if model == "Neon"}, {"Failure cases", "Final review"})
        self.assertEqual(set(cast.values()), {"Opus", "Neon"})
        self.assertNotIn("gpt-", text)

        # Both models use the same targets as the three-provider teams.
        def targets(name):
            return {row for row in skill_text(name).splitlines() if row.startswith("|") and "`{" in row}
        shared = {row for row in targets("feature-team") if "`codex`" not in row}
        self.assertEqual(targets("opus-neon-team"), shared)

        readme = (install.SOURCE.parent / "README.md").read_text(encoding="utf-8").splitlines()
        for seat, model in cast.items():
            self.assertIn(f"| {seat} | {model} |", readme)

    def test_shared_routing_stays_identical(self):
        def routing(name):
            section = skill_text(name).split("## Route in T3 Code", 1)[1].split("\n## ", 1)[0]
            return re.sub(r"^\| Seat \|.*?\n\n", "", section, flags=re.M | re.S)
        self.assertEqual(routing("feature-team"), routing("research-team"))
