import sys
import tempfile
import unittest
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SKILL_ROOT / "scripts"))

from audit_site import (  # noqa: E402
    _route_diversity_contract,
    _site_scale_contract,
    audit_passed,
    audit_site,
    language_intent_pass,
    language_lock_pass,
)

try:
    import playwright  # noqa: F401
    PLAYWRIGHT_IMPORT_ERROR = None
except Exception as exc:  # pragma: no cover - environment-dependent
    PLAYWRIGHT_IMPORT_ERROR = exc



class LanguageLockTests(unittest.TestCase):
    def test_chinese_page_must_be_chinese_dominant_with_zh_lang(self):
        self.assertTrue(
            language_lock_pass(
                {"lang": "zh-CN", "cjk_chars": 400, "latin_letters": 40, "latin_share": 0.09},
                "zh-CN",
            )
        )
        self.assertFalse(
            language_lock_pass(
                {"lang": "en", "cjk_chars": 400, "latin_letters": 40, "latin_share": 0.09},
                "zh-CN",
            )
        )
        self.assertFalse(
            language_lock_pass(
                {"lang": "zh-CN", "cjk_chars": 40, "latin_letters": 400, "latin_share": 0.91},
                "zh-CN",
            )
        )

    def test_english_page_must_be_english_dominant(self):
        self.assertTrue(
            language_lock_pass(
                {"lang": "en", "cjk_chars": 0, "latin_letters": 900, "latin_share": 1.0},
                "en",
            )
        )
        self.assertFalse(
            language_lock_pass(
                {"lang": "zh-CN", "cjk_chars": 800, "latin_letters": 90, "latin_share": 0.1},
                "en",
            )
        )

    def test_bilingual_expectation_requires_both_scripts(self):
        self.assertTrue(
            language_lock_pass(
                {"lang": "zh-CN", "cjk_chars": 200, "latin_letters": 200, "latin_share": 0.5},
                "zh-CN+en",
            )
        )
        self.assertFalse(
            language_lock_pass(
                {"lang": "zh-CN", "cjk_chars": 400, "latin_letters": 10, "latin_share": 0.02},
                "zh-CN+en",
            )
        )


class LanguageIntentTests(unittest.TestCase):
    def test_chinese_request_defaults_to_english(self):
        self.assertTrue(
            language_intent_pass(
                {"lang": "en", "cjk_chars": 0, "latin_letters": 200, "latin_share": 1.0},
                "en",
                "做一个给社区读者使用的阅览室网站，能浏览新书、预约座位。",
            )
        )

    def test_language_topic_is_not_a_language_request(self):
        for request in (
            "Build a Chinese restaurant site with a menu and bookings.",
            "Build a Chinese-learning app for beginners.",
            "做一个中文学习网站，帮助外国人学汉字。",
        ):
            with self.subTest(request=request):
                self.assertTrue(
                    language_intent_pass(
                        {"lang": "en", "cjk_chars": 0, "latin_letters": 200, "latin_share": 1.0},
                        "en",
                        request,
                    )
                )

    def test_chat_language_does_not_override_interface_language(self):
        self.assertTrue(
            language_intent_pass(
                {"lang": "en", "cjk_chars": 0, "latin_letters": 200, "latin_share": 1.0},
                "en",
                "用中文回答我，但页面用英文。",
            )
        )
        self.assertTrue(
            language_intent_pass(
                {"lang": "en", "cjk_chars": 0, "latin_letters": 200, "latin_share": 1.0},
                "en",
                "用中文解释这个方案即可，界面保持默认。",
            )
        )

    def test_chinese_request_can_explicitly_ask_for_english(self):
        self.assertTrue(
            language_intent_pass(
                {"lang": "en", "cjk_chars": 0, "latin_letters": 200, "latin_share": 1.0},
                "en",
                "做一个英文阅览室网站，能浏览新书、预约座位。",
            )
        )

    def test_chinese_page_requires_explicit_chinese_intent(self):
        self.assertFalse(
            language_intent_pass(
                {"lang": "zh-CN", "cjk_chars": 200, "latin_letters": 0, "latin_share": 0.0},
                "zh-CN",
                "做一个给社区读者使用的阅览室网站，能浏览新书、预约座位。",
            )
        )
        self.assertTrue(
            language_intent_pass(
                {"lang": "zh-CN", "cjk_chars": 200, "latin_letters": 0, "latin_share": 0.0},
                "zh-CN",
                "请用中文做一个给社区读者使用的阅览室网站，能浏览新书、预约座位。",
            )
        )

    def test_language_evidence_can_supply_explicit_chinese_intent(self):
        self.assertTrue(
            language_intent_pass(
                {"lang": "zh-CN", "cjk_chars": 200, "latin_letters": 0, "latin_share": 0.0},
                "zh-CN",
                "做一个给社区读者使用的阅览室网站，能浏览新书、预约座位。",
                "请用中文",
            )
        )

    def test_explicit_chinese_request_blocks_english_output(self):
        self.assertFalse(
            language_intent_pass(
                {"lang": "en", "cjk_chars": 0, "latin_letters": 200, "latin_share": 1.0},
                "en",
                "请用中文做一个阅览室网站，能浏览新书、预约座位。",
            )
        )

    def test_english_request_cannot_silently_become_chinese(self):
        self.assertFalse(
            language_intent_pass(
                {"lang": "zh-CN", "cjk_chars": 200, "latin_letters": 0, "latin_share": 0.0},
                "zh-CN",
                "Build a community reading room where readers can browse new arrivals and reserve a seat.",
            )
        )

    def test_bilingual_request_requires_bilingual_page(self):
        self.assertTrue(
            language_intent_pass(
                {"lang": "zh-CN", "cjk_chars": 100, "latin_letters": 100, "latin_share": 0.5},
                "zh-CN+en",
                "做一个中英双语阅览室网站，能浏览新书、预约座位。",
            )
        )
        self.assertFalse(
            language_intent_pass(
                {"lang": "en", "cjk_chars": 0, "latin_letters": 200, "latin_share": 1.0},
                "en",
                "做一个中英双语阅览室网站，能浏览新书、预约座位。",
            )
        )

    def test_negated_chinese_mention_is_not_a_chinese_request(self):
        self.assertTrue(
            language_intent_pass(
                {"lang": "en", "cjk_chars": 0, "latin_letters": 200, "latin_share": 1.0},
                "en",
                "Build the reading room in English; do not use Chinese.",
            )
        )
        self.assertFalse(
            language_intent_pass(
                {"lang": "zh-CN", "cjk_chars": 200, "latin_letters": 0, "latin_share": 0.0},
                "zh-CN",
                "做一个英文阅览室网站，不要中文。",
            )
        )


class SiteScaleTests(unittest.TestCase):
    def _pages(self, count: int, duplicate_role: bool = False) -> list[dict]:
        roles = ["orientation", "catalog", "detail", "task", "story", "support"]
        return [
            {
                "id": f"p{index}",
                "path": "/" if index == 0 else f"/p{index}/",
                "role": roles[0] if duplicate_role and index > 0 else roles[index % len(roles)],
                "purpose": f"Distinct purpose {index} for this route.",
            }
            for index in range(count)
        ]

    def test_standard_requires_six_to_eight_routes(self):
        spec = {"site_map": {"scale": "standard"}}
        self.assertFalse(_site_scale_contract(spec, self._pages(5))["pass"])
        self.assertTrue(_site_scale_contract(spec, self._pages(6))["pass"])
        self.assertTrue(_site_scale_contract(spec, self._pages(8))["pass"])
        self.assertFalse(_site_scale_contract(spec, self._pages(9))["pass"])

    def test_compact_requires_four_routes_and_user_evidence(self):
        spec = {"site_map": {"scale": "compact", "compact_evidence": "User asked for four routes."}}
        self.assertTrue(_site_scale_contract(spec, self._pages(4))["pass"])
        self.assertFalse(_site_scale_contract({"site_map": {"scale": "compact"}}, self._pages(4))["pass"])
        self.assertFalse(_site_scale_contract(spec, self._pages(3))["pass"])

    def test_route_diversity_requires_four_roles_and_distinct_purpose(self):
        self.assertTrue(_route_diversity_contract(self._pages(6)))
        self.assertFalse(_route_diversity_contract(self._pages(6, duplicate_role=True)))
        pages = self._pages(6)
        pages[1]["purpose"] = pages[0]["purpose"]
        self.assertFalse(_route_diversity_contract(pages))


class AuditPassTests(unittest.TestCase):
    def test_passes_only_when_failures_are_zero_and_runtime_is_clean(self):
        report = {
            "summary": {"failed": 0},
            "checks": {"runtime_clean": True},
            "screenshots": {"desktop": "desktop.png", "mobile": "mobile.png"},
        }
        self.assertTrue(audit_passed(report))
        report["checks"]["runtime_clean"] = False
        self.assertFalse(audit_passed(report))
        report["checks"]["runtime_clean"] = True
        report["summary"]["failed"] = 1
        self.assertFalse(audit_passed(report))

    def test_missing_evidence_is_not_a_pass(self):
        self.assertFalse(audit_passed({}))
        self.assertFalse(audit_passed({"summary": {"failed": 0}}))
        self.assertFalse(audit_passed({"checks": {"runtime_clean": True}}))


@unittest.skipIf(PLAYWRIGHT_IMPORT_ERROR is not None, f"playwright unavailable: {PLAYWRIGHT_IMPORT_ERROR}")
class AuditSiteTests(unittest.TestCase):
    def test_audit_runs_desktop_mobile_and_acceptance_mapping(self):
        spec = {
            "project": {"language": "en"},
            "acceptance_criteria": [
                {
                    "id": "AC-01",
                    "category": "responsive",
                    "criterion": "No horizontal overflow",
                    "check": "desktop and mobile overflow",
                    "evidence": "audit",
                    "auto_check": "no_horizontal_overflow",
                },
                {
                    "id": "AC-02",
                    "category": "accessibility",
                    "criterion": "Interface language matches the spec",
                    "check": "html lang and visible script balance",
                    "evidence": "language audit",
                    "auto_check": "language_lock",
                },
                {
                    "id": "AC-03",
                    "category": "visual",
                    "criterion": "Manual visual review",
                    "check": "inspect screenshots",
                    "evidence": "screenshots",
                    "auto_check": "manual",
                },
            ]
        }
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            site = root / "site"
            site.mkdir()
            (site / "index.html").write_text(
                """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Audit fixture</title>
<style>
  body { margin: 0; font-family: sans-serif; background: #f4efe5; color: #1f241f; }
  main { max-width: 70ch; padding: 2rem; }
  button { min-height: 44px; min-width: 44px; }
  :focus-visible { outline: 2px solid #b54e32; outline-offset: 3px; }
  @media (prefers-reduced-motion: reduce) {
    *, *::before, *::after { animation: none !important; transition: none !important; }
  }
</style>
</head>
<body><main><h1>Menu</h1><p>Today's dishes are prepared with local ingredients and served with a clear explanation of allergens. This audit fixture contains enough visible English copy to measure script dominance reliably.</p><button type="button">Book a table</button></main></body>
</html>
""",
                encoding="utf-8",
            )
            report = audit_site(
                site_dir=site,
                spec=spec,
                out=root / "verification" / "report.json",
                screenshots=root / "verification" / "screenshots",
            )
            self.assertEqual(report["summary"]["failed"], 0)
            self.assertTrue((root / "verification" / "screenshots" / "desktop.png").exists())
            self.assertTrue((root / "verification" / "screenshots" / "mobile.png").exists())
            self.assertEqual(report["acceptance_criteria"][0]["result"], "pass")
            self.assertEqual(report["acceptance_criteria"][1]["result"], "pass")
            self.assertEqual(report["acceptance_criteria"][2]["result"], "manual")


if __name__ == "__main__":
    unittest.main()
