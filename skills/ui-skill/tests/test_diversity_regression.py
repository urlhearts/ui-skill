import json
import sys
import tempfile
import unittest
from collections import Counter
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SKILL_ROOT / "scripts"))

from portfolio import record_family_choice  # noqa: E402
from prepare import prepare  # noqa: E402

KNOWLEDGE_DIR = SKILL_ROOT / "knowledge"

CASES = {
    "bakery": {
        "subject": "Neighborhood sourdough bakery",
        "objects": ["bread", "daily bake", "preorder"],
        "job": "Browse today's bake, inspect a loaf, and reserve a pickup slot",
        "shapes": ["products", "categories", "booking", "story"],
    },
    "coffee": {
        "subject": "Small-lot coffee roastery",
        "objects": ["coffee lot", "roast profile", "subscription"],
        "job": "Browse coffee lots, understand flavor, and build a subscription",
        "shapes": ["products", "categories", "recipes", "subscription"],
    },
    "ramen": {
        "subject": "Late-night ramen counter",
        "objects": ["bowl", "broth", "seat slot"],
        "job": "Read the menu, compare broths, and book a counter seat",
        "shapes": ["menu", "booking", "story", "categories"],
    },
    "wine": {
        "subject": "Natural wine bar",
        "objects": ["bottle", "glass pour", "tasting table"],
        "job": "Browse bottles by mood, inspect a producer, and reserve a table",
        "shapes": ["products", "categories", "booking", "story"],
    },
    "mealprep": {
        "subject": "Weekly meal-prep service",
        "objects": ["meal plan", "dish", "delivery window"],
        "job": "Compare weekly plans, inspect meals, and schedule a delivery",
        "shapes": ["products", "comparison", "booking", "subscription"],
    },
    "farmshop": {
        "subject": "Farm shop and seasonal produce box",
        "objects": ["produce box", "farm", "pickup slot"],
        "job": "Browse seasonal boxes, inspect what is inside, and reserve pickup",
        "shapes": ["products", "categories", "booking", "story"],
    },
    "supperclub": {
        "subject": "Travelling supper club",
        "objects": ["dinner event", "menu", "seat"],
        "job": "Browse upcoming dinners, inspect a menu, and reserve seats",
        "shapes": ["events", "menu", "booking", "story"],
    },
}


def brief_for(name, case):
    return {
        "request": f"Build an English website for a {case['subject'].lower()} where visitors can {case['job'].lower()}.",
        "language": "en",
        "subject": {"value": case["subject"], "status": "explicit", "evidence": case["subject"]},
        "product_form": {"value": "Responsive multi-page website", "status": "explicit", "evidence": "website"},
        "audience": {"value": "Local food and drink customers", "status": "explicit", "evidence": "customers"},
        "primary_job": {"value": case["job"], "status": "explicit", "evidence": case["job"]},
        "core_objects": {"value": case["objects"], "status": "explicit", "evidence": ", ".join(case["objects"])},
        "state_model": {"value": "Local selection and reservation state", "status": "assumed", "evidence": "no backend specified"},
        "constraints": {"value": ["distinct composition", "accessible interaction"], "status": "explicit", "evidence": "website"},
        "tone": ["warm", "editorial", "crafted"],
        "job_tags": ["browse", "compare", "book"],
        "scenario_tags": ["food", "hospitality", "local", "ecommerce"],
        "content_shapes": case["shapes"],
        "avoid": ["generic hero cards", "stock photography", "fake checkout"],
        "unknowns": [],
        "contradictions": [],
        "assumptions": ["Reservations are local demos."],
    }


class DiversityRegressionTests(unittest.TestCase):
    def test_similar_briefs_do_not_collapse_on_the_first_direction(self):
        ranks = []
        first_direction_hits = 0
        families = []
        anchors = []
        budgets_ok = True
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            history_path = root / "composition-history.json"
            for name, case in CASES.items():
                run = root / name
                run.mkdir()
                brief_path = run / "brief.json"
                brief_path.write_text(json.dumps(brief_for(name, case), indent=2), encoding="utf-8")
                result = prepare(brief_path, KNOWLEDGE_DIR, run / ".ui-skill", history_path)
                bundle = json.loads((run / ".ui-skill" / "directions.json").read_text(encoding="utf-8"))
                recommended = (bundle.get("selection") or {}).get("recommended_direction_id")
                directions = bundle["directions"]
                chosen = next((item for item in directions if item["id"] == recommended), directions[0])
                ranks.append(int(chosen.get("retrieval_rank", 0)))
                first_direction_hits += chosen is directions[0]
                families.append(str(chosen.get("composition_family") or chosen.get("id")))
                anchors.append(str(chosen.get("anchor_pattern_id") or "principle"))
                record_family_choice(
                    history_path,
                    str(chosen.get("composition_family") or chosen.get("id")),
                    brief_id=name,
                )
                for direction in directions:
                    budget = direction.get("reuse_budget") or {}
                    if not {
                        "source_contributions",
                        "must_transform",
                        "ledger_contract",
                    }.issubset(budget):
                        budgets_ok = False

        # The regression is about avoiding a single default, not about forcing
        # artificial variety.  Three distinct families across seven related
        # briefs is the minimum signal that retrieval is composing.
        self.assertGreaterEqual(len(set(families)), 3, families)
        family_counts = Counter(families)
        self.assertLessEqual(family_counts.most_common(1)[0][1] / len(CASES), 0.5, families)
        self.assertLessEqual(first_direction_hits / len(CASES), 0.6, (ranks, families))
        self.assertTrue(budgets_ok)
        self.assertGreaterEqual(len(set(anchors)), 3, anchors)


if __name__ == "__main__":
    unittest.main()
