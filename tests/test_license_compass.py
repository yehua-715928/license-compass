"""License Compass 的单元测试（仅使用标准库 unittest）。"""

from __future__ import annotations

import contextlib
import io
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import license_compass as lc  # noqa: E402


REQUIRED_FIELDS = {
    "spdx",
    "name",
    "group",
    "summary",
    "commercial_use",
    "modification",
    "distribution",
    "private_use",
    "patent_grant",
    "source_disclosure",
    "same_license",
    "network_trigger",
    "closed_derivative",
    "conditions",
    "limitations",
}


class LicenseDataTest(unittest.TestCase):
    def test_all_licenses_have_required_fields(self):
        for key, lic in lc.LICENSES.items():
            with self.subTest(key=key):
                self.assertEqual(lic["spdx"], key)
                self.assertTrue(REQUIRED_FIELDS.issubset(lic.keys()))
                self.assertIsInstance(lic["conditions"], list)
                self.assertIsInstance(lic["limitations"], list)
                self.assertTrue(lic["conditions"])
                self.assertTrue(lic["limitations"])

    def test_aliases_point_to_existing_licenses(self):
        for alias, target in lc._ALIASES.items():
            with self.subTest(alias=alias):
                self.assertIn(target, lc.LICENSES)

    def test_lookup_is_case_insensitive(self):
        self.assertEqual(lc.get_license("mit")["spdx"], "MIT")
        self.assertEqual(lc.get_license("  apache-2.0 ")["spdx"], "Apache-2.0")
        self.assertEqual(lc.get_license("GPLv3")["spdx"], "GPL-3.0")
        self.assertEqual(lc.get_license("bsd")["spdx"], "BSD-3-Clause")

    def test_unknown_license_raises(self):
        with self.assertRaises(ValueError) as ctx:
            lc.get_license("WTFPL")
        self.assertIn("WTFPL", str(ctx.exception))


class RecommendTest(unittest.TestCase):
    def test_default_recommends_mit_first(self):
        recs = lc.recommend()
        self.assertEqual(recs[0]["spdx"], "MIT")
        self.assertIn("Apache-2.0", [r["spdx"] for r in recs])
        self.assertEqual(len({r["spdx"] for r in recs}), len(recs))

    def test_patent_prefers_apache(self):
        recs = lc.recommend(patent=True)
        self.assertEqual(recs[0]["spdx"], "Apache-2.0")
        self.assertIn("专利授权", recs[0]["reason"])

    def test_closed_recommendations_exclude_strong_copyleft(self):
        for rec in lc.recommend(closed=True):
            self.assertNotIn(rec["spdx"], {"GPL-3.0", "AGPL-3.0", "LGPL-3.0", "MPL-2.0"})

    def test_keep_open_recommends_gpl(self):
        recs = lc.recommend(keep_open=True)
        self.assertEqual(recs[0]["spdx"], "GPL-3.0")

    def test_network_prefers_agpl(self):
        recs = lc.recommend(keep_open=True, network=True)
        self.assertEqual(recs[0]["spdx"], "AGPL-3.0")

    def test_library_prefers_lgpl(self):
        recs = lc.recommend(keep_open=True, library=True)
        self.assertEqual(recs[0]["spdx"], "LGPL-3.0")
        self.assertIn("MPL-2.0", [r["spdx"] for r in recs])

    def test_closed_and_keep_open_conflict(self):
        with self.assertRaises(ValueError):
            lc.recommend(closed=True, keep_open=True)

    def test_all_reasons_are_non_empty(self):
        combos = [
            {},
            {"patent": True},
            {"closed": True},
            {"closed": True, "patent": True},
            {"keep_open": True},
            {"keep_open": True, "network": True},
            {"keep_open": True, "library": True},
            {"library": True},
        ]
        for kwargs in combos:
            with self.subTest(kwargs=kwargs):
                for rec in lc.recommend(**kwargs):
                    self.assertTrue(rec["reason"].strip())
                    self.assertIn(rec["spdx"], lc.LICENSES)


class RenderTest(unittest.TestCase):
    def test_display_width_handles_cjk(self):
        self.assertEqual(lc.display_width("MIT"), 3)
        self.assertEqual(lc.display_width("许可证"), 6)

    def test_table_rejects_ragged_rows(self):
        with self.assertRaises(ValueError):
            lc.render_table(["A", "B"], [["only-one"]])

    def test_comparison_contains_all_licenses(self):
        table = lc.render_comparison(
            [lc.get_license("MIT"), lc.get_license("Apache-2.0")]
        )
        self.assertIn("MIT", table)
        self.assertIn("Apache-2.0", table)
        self.assertIn("专利授权", table)


class CliTest(unittest.TestCase):
    def run_cli(self, argv):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = lc.main(argv)
        return code, out.getvalue(), err.getvalue()

    def test_list(self):
        code, out, _ = self.run_cli(["list"])
        self.assertEqual(code, 0)
        for spdx in lc.LICENSES:
            self.assertIn(spdx, out)

    def test_show_json(self):
        code, out, _ = self.run_cli(["show", "mit", "--json"])
        self.assertEqual(code, 0)
        payload = json.loads(out)
        self.assertEqual(payload["spdx"], "MIT")

    def test_compare_json(self):
        code, out, _ = self.run_cli(["compare", "MIT", "Apache-2.0", "--json"])
        self.assertEqual(code, 0)
        payload = json.loads(out)
        self.assertEqual([item["spdx"] for item in payload], ["MIT", "Apache-2.0"])

    def test_compare_needs_two(self):
        code, _, err = self.run_cli(["compare", "MIT"])
        self.assertEqual(code, 2)
        self.assertIn("至少需要两个", err)

    def test_suggest_json(self):
        code, out, _ = self.run_cli(["suggest", "--patent", "--json"])
        self.assertEqual(code, 0)
        payload = json.loads(out)
        self.assertEqual(payload["recommendations"][0]["spdx"], "Apache-2.0")

    def test_unknown_show_returns_2(self):
        code, _, err = self.run_cli(["show", "NOT-A-LICENSE"])
        self.assertEqual(code, 2)
        self.assertIn("未知许可证", err)

    def test_conflicting_flags_return_2(self):
        code, _, err = self.run_cli(["suggest", "--closed", "--keep-open"])
        self.assertEqual(code, 2)
        self.assertIn("冲突", err)


if __name__ == "__main__":
    unittest.main()
