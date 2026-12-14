"""Tests for the tally.py extensions (any_not_in, in_field, extra_groups) and the rules that use them.
Run: python3 -m unittest discover -s tests"""
import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

from helpers import ROOT

SHARED = ROOT / "_shared" / "scripts" / "tally.py"
NOW = "2026-12-14T12:00:00Z"


def tally(rules_path, rows, *sets, rules=None):
    with tempfile.TemporaryDirectory() as d:
        if rules is not None:
            rules_path = Path(d) / "rules.json"
            rules_path.write_text(json.dumps(rules))
        data = Path(d) / "rows.json"
        data.write_text(json.dumps(rows))
        cmd = [sys.executable, str(SHARED), "--rules", str(rules_path), "--data", str(data), "--now", NOW]
        for s in sets:
            cmd += ["--set", s]
        p = subprocess.run(cmd, capture_output=True, text=True)
        assert p.returncode == 0, p.stderr
        return json.loads(p.stdout)


def alert(i, device, site, monitor, hours_ago=1):
    ts = int((datetime(2026, 12, 14, 12, tzinfo=timezone.utc).timestamp() - hours_ago * 3600) * 1000)
    return {"id": i, "device": device, "site": site, "monitor": monitor, "priority": "High", "resolved": False, "timestamp": ts}


class CopiesMatchShared(unittest.TestCase):
    def test_every_skill_copy_is_identical(self):
        want = hashlib.md5(SHARED.read_bytes()).hexdigest()
        bad = [str(p.relative_to(ROOT)) for p in ROOT.glob("*/*/scripts/tally.py")
               if hashlib.md5(p.read_bytes()).hexdigest() != want]
        self.assertEqual(bad, [])


class StormRules(unittest.TestCase):
    rules = ROOT / "drmm" / "drmm-alert-storm-triage" / "references" / "rules.json"

    def test_storm_driver_and_sites(self):
        rows = [alert(i, "SRV1", "Alpha", "disk" if i % 3 else "cpu") for i in range(25)]
        rows += [alert(100 + i, "SRV2", "Alpha", "cpu") for i in range(5)]
        rows += [alert(200 + i, "PC9", "Beta", "cpu") for i in range(21)]
        rows += [alert(300, "SRV1", "Alpha", "disk", hours_ago=24 * 10)]  # outside the 7-day window
        out = tally(self.rules, rows)["extra_groups"]
        dev = {g["group"]: g for g in out["devices"]["groups"]}
        self.assertEqual(dev["SRV1"]["rows"], 25)  # the old alert is not counted
        self.assertTrue(dev["SRV1"]["at_or_over"])
        self.assertEqual(dev["SRV1"]["driver"]["value"], "disk")
        self.assertFalse(dev["SRV2"]["at_or_over"])
        self.assertEqual(out["devices"]["groups_at_or_over"], 2)
        site = {g["group"]: g for g in out["sites"]["groups"]}
        self.assertEqual(site["Alpha"]["rows"], 30)
        self.assertEqual(site["Alpha"]["distinct"], 2)
        self.assertEqual(site["Alpha"]["distinct_at_or_over"], 1)
        self.assertEqual(site["Beta"]["distinct_at_or_over"], 1)

    def test_cap_and_storm_count_parameter(self):
        rows = [alert(i, "SRV1", "Alpha", "cpu") for i in range(50)]
        out = tally(self.rules, rows, "storm_count=60")["extra_groups"]
        g = out["devices"]["groups"][0]
        self.assertTrue(g["at_cap"])
        self.assertFalse(g["at_or_over"])

    def test_default_window_is_seven_days(self):
        rules = json.loads(self.rules.read_text())
        self.assertEqual(rules["defaults"]["window_days"], 7)
        self.assertEqual(rules["defaults"]["storm_count"], 20)


class LocalAdminRules(unittest.TestCase):
    rules = ROOT / "drmm" / "drmm-local-admin-audit" / "references" / "rules.json"

    def flags(self, out):
        return {r["label"]: r["flags"] for r in out["top"]}

    def test_unexpected_admin_and_logged_on_user(self):
        rows = [
            {"id": 1, "name": "A", "site": "S", "admins": ["Administrator", "bob"], "admin_count": 2, "logged_on_user": "BOB"},
            {"id": 2, "name": "B", "site": "S", "admins": ["administrator"], "admin_count": 1, "logged_on_user": "alice"},
        ]
        out = tally(self.rules, rows)
        f = self.flags(out)
        self.assertIn("unexpected_admin", f["A"])
        self.assertIn("user_is_admin", f["A"])
        self.assertNotIn("B", f)  # nothing flagged on B

    def test_allowed_list_from_set(self):
        rows = [{"id": 1, "name": "A", "site": "S", "admins": ["Administrator", "msp"], "admin_count": 2}]
        out = tally(self.rules, rows, "allowed_admins=Administrator,msp")
        self.assertEqual(out["flags"]["unexpected_admin"]["flagged"], 0)
        self.assertEqual(out["flags"]["unexpected_admin"]["clear"], 1)

    def test_unread_list_is_unknown_not_clear(self):
        rows = [{"id": 1, "name": "A", "site": "S"}]
        out = tally(self.rules, rows)
        self.assertEqual(out["flags"]["unexpected_admin"]["unknown"], 1)
        self.assertEqual(out["flags"]["user_is_admin"]["unknown"], 1)


class FilterBuilderTemplate(unittest.TestCase):
    def test_per_run_all_rule(self):
        rules = {"entity": "device", "key": "id", "label": "name", "top": 25,
                 "flags": [{"id": "matches", "label": "m", "severity": "high", "when": {"all": [
                     {"field": "device_type", "op": "eq", "value": "Notebook"},
                     {"field": "last_seen", "op": "older_than_days", "value": 7}]}}]}
        rows = [{"id": 1, "name": "old", "device_type": "Notebook", "last_seen": "2026-11-01T00:00:00Z"},
                {"id": 2, "name": "new", "device_type": "Notebook", "last_seen": "2026-12-13T00:00:00Z"},
                {"id": 3, "name": "pc", "device_type": "Desktop", "last_seen": "2026-11-01T00:00:00Z"}]
        out = tally(None, rows, rules=rules)
        self.assertEqual(out["flags"]["matches"]["flagged"], 1)
        self.assertEqual(out["top"][0]["label"], "old")


class HelpFlag(unittest.TestCase):
    def test_help_prints_usage_and_exits_zero(self):
        for rel in ("drmm/drmm-patch-failure-recovery/scripts/patch_cause.py",
                    "drmm/drmm-windows-10-exit-planner/scripts/win10_exit.py"):
            p = subprocess.run([sys.executable, str(ROOT / rel), "--help"], capture_output=True, text=True)
            self.assertEqual(p.returncode, 0, p.stderr)
            self.assertIn("Input", p.stdout)


if __name__ == "__main__":
    unittest.main()
