"""Protect the team routing contract and make newly added skills discoverable."""

import json
from pathlib import Path
import sys
import unittest

# Support unittest discovery from both the checkout and its parent.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import install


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
            "gpt-6.3-astra": ("GPT-6.3 Astra", "Extra High", "codex", {"reasoningEffort": "xhigh"}),
            "gpt-6.2-sol": ("GPT-6.2 Sol", "Extra High", "codex", {"reasoningEffort": "xhigh"}),
            "claude-opus-5-5": ("Claude Opus 5.5", "High", "claudeAgent", {"effort": "high"}),
            "gemini-4-neon": ("Gemini 4 Neon", "High", "antigravity", {"thought_level": "high"}),
        }
        for skill in ("research-team", "feature-team"):
            with self.subTest(skill=skill):
                text = (install.SOURCE / skill / "SKILL.md").read_text(encoding="utf-8")
                routes = {}
                for row in text.splitlines():
                    if not row.startswith("|") or "`{" not in row:
                        continue
                    fields = [s.strip(" `") for s in row.strip("|").split("|")]
                    name, effort, provider, model, settings = fields
                    self.assertNotIn(model, routes)
                    routes[model] = (name, effort, provider, json.loads(settings))
                self.assertEqual(routes, expected)
