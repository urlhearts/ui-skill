import sys
import unittest
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SKILL_ROOT / "scripts"))

from compile_knowledge import compile_patterns, parse_readme  # noqa: E402


README = """# Demo Toy

> Plant a small world.

| | |
|---|---|
| Category | [Games, 3D & Interactive Toys](../../README.md#games) |
| Site type | [Toy](../../types/toy.md) |
| Style | [Playful](../../styles/playful.md) |
| Effects | Generative / Canvas, 3D / WebGL |
| Pages | 1 |
"""


class CompileKnowledgeTests(unittest.TestCase):
    def test_parse_readme_extracts_compact_metadata(self):
        source = parse_readme(README, "demo-toy")
        self.assertEqual(source["slug"], "demo-toy")
        self.assertEqual(source["title"], "Demo Toy")
        self.assertEqual(source["tagline"], "Plant a small world.")
        self.assertEqual(source["category"], "Games, 3D & Interactive Toys")
        self.assertEqual(source["site_types"], ["Toy"])
        self.assertEqual(source["styles"], ["Playful"])
        self.assertEqual(source["effects"], ["Generative / Canvas", "3D / WebGL"])
        self.assertEqual(source["pages"], 1)

    def test_compile_patterns_attaches_provenance(self):
        source = parse_readme(README, "demo-toy")
        pattern = {
            "id": "toy-stage",
            "match_tags": ["toy", "playful"],
            "provenance_source_ids": [],
            "source_count": 0,
        }
        compiled = compile_patterns([pattern], [source])
        self.assertEqual(compiled[0]["provenance_source_ids"], ["demo-toy"])
        self.assertEqual(compiled[0]["source_count"], 1)


if __name__ == "__main__":
    unittest.main()
