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


_DEFAULT = object()


def alert(i, device, site, monitor, hours_ago=1, device_uid=_DEFAULT, resolved=False, site_uid=_DEFAULT):
    ts = int((datetime(2026, 12, 14, 12, tzinfo=timezone.utc).timestamp() - hours_ago * 3600) * 1000)
    row = {"id": i, "device": device, "site": site, "monitor": monitor, "priority": "High", "resolved": resolved, "timestamp": ts}
    if device_uid is _DEFAULT:
        if device is not None:
            row["device_uid"] = f"{site}:{device}"
    elif device_uid is not None:
        row["device_uid"] = device_uid
    if site_uid is _DEFAULT:
        row["site_uid"] = f"uid-{site}"
    elif site_uid is not None:
        row["site_uid"] = site_uid
    return row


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
        self.assertEqual(dev["Alpha:SRV1"]["rows"], 25)  # the old alert is not counted
        self.assertEqual(dev["Alpha:SRV1"]["device"], "SRV1")
        self.assertEqual(dev["Alpha:SRV1"]["site"], "Alpha")
        self.assertTrue(dev["Alpha:SRV1"]["at_or_over"])
        self.assertEqual(dev["Alpha:SRV1"]["driver"]["value"], "disk")
        self.assertFalse(dev["Alpha:SRV2"]["at_or_over"])
        self.assertEqual(out["devices"]["groups_at_or_over"], 2)
        site = {g["group"]: g for g in out["sites"]["groups"]}
        self.assertEqual(site["uid-Alpha"]["rows"], 30)
        self.assertEqual(site["uid-Alpha"]["site"], "Alpha")
        self.assertEqual(site["uid-Alpha"]["distinct"], 2)
        self.assertEqual(site["uid-Alpha"]["distinct_at_or_over"], 1)
        self.assertEqual(site["uid-Beta"]["distinct_at_or_over"], 1)

    def test_same_hostname_across_sites_does_not_merge_storms(self):
        rows = [alert(i, "DC01", "Alpha", "cpu") for i in range(12)]
        rows += [alert(100 + i, "DC01", "Beta", "disk") for i in range(12)]
        out = tally(self.rules, rows)["extra_groups"]
        self.assertEqual(out["devices"]["groups_total"], 2)
        self.assertEqual(out["devices"]["groups_at_or_over"], 0)
        for g in out["devices"]["groups"]:
            self.assertEqual(g["rows"], 12)
            self.assertFalse(g["at_or_over"])

    def test_duplicate_alert_ids_across_open_and_resolved_counted_once(self):
        rows = [alert(i, "SRV1", "Alpha", "cpu", resolved=False) for i in range(19)]
        rows.append(alert(0, "SRV1", "Alpha", "cpu", resolved=True))  # resolved between reads
        res = tally(self.rules, rows)
        self.assertEqual(res["rows_read"], 19)
        g = res["extra_groups"]["devices"]["groups"][0]
        self.assertEqual(g["rows"], 19)
        self.assertFalse(g["at_or_over"])
        self.assertEqual(res["extra_groups"]["devices"]["groups_at_or_over"], 0)
        self.assertEqual(res["rows_deduped"], 1)
        self.assertEqual(res["flags"]["open"]["flagged"], 18)  # the resolved copy, read last, wins

    def test_renamed_site_stays_one_group(self):
        rows = [alert(i, f"PC{i}", "Old name", "cpu", site_uid="s1") for i in range(10)]
        rows += [alert(100 + i, f"PC{i}", "New name", "cpu", site_uid="s1") for i in range(10)]
        site = tally(self.rules, rows)["extra_groups"]["sites"]["groups"]
        self.assertEqual(len(site), 1)
        self.assertEqual(site[0]["rows"], 20)

    def test_undated_alerts_are_unknown_not_dropped(self):
        rows = [alert(i, "SRV1", "Alpha", "cpu") for i in range(25)]
        for r in rows:
            del r["timestamp"]
        out = tally(self.rules, rows)["extra_groups"]
        self.assertEqual(out["devices"]["groups"], [])
        self.assertEqual(out["devices"]["unknown_rows"], 25)
        self.assertEqual(out["sites"]["unknown_rows"], 25)

    def test_capped_device_counts_as_unknown_storm_in_site(self):
        rows = [alert(i, "SRV1", "Alpha", "cpu") for i in range(50)]
        site = tally(self.rules, rows, "storm_count=60")["extra_groups"]["sites"]["groups"][0]
        self.assertEqual(site["distinct_at_or_over"], 0)
        self.assertEqual(site["distinct_unknown"], 1)

    def test_missing_group_key_does_not_fabricate_storm(self):
        rows = [alert(i, None, "Alpha", "cpu", device_uid=None) for i in range(25)]
        out = tally(self.rules, rows)["extra_groups"]["devices"]
        self.assertEqual(out["groups"], [])
        self.assertEqual(out["groups_total"], 0)
        self.assertEqual(out["groups_at_or_over"], 0)
        self.assertEqual(out["unknown_rows"], 25)

    def test_cap_and_storm_count_parameter(self):
        rows = [alert(i, "SRV1", "Alpha", "cpu") for i in range(50)]
        rows += [alert(100 + i, "SRV2", "Alpha", "cpu") for i in range(30)]
        out = tally(self.rules, rows, "storm_count=60")["extra_groups"]["devices"]
        dev = {g["group"]: g for g in out["groups"]}
        self.assertTrue(dev["Alpha:SRV1"]["at_cap"])
        self.assertIsNone(dev["Alpha:SRV1"]["at_or_over"])
        self.assertFalse(dev["Alpha:SRV2"]["at_cap"])
        self.assertFalse(dev["Alpha:SRV2"]["at_or_over"])
        self.assertEqual(out["groups_at_or_over"], 0)
        self.assertEqual(out["groups_unknown"], 1)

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
            {"id": 1, "name": "A", "site": "S", "admins": ["Administrator", "bob"], "logged_on_user": "BOB"},
            {"id": 2, "name": "B", "site": "S", "admins": ["administrator"], "logged_on_user": "alice"},
        ]
        out = tally(self.rules, rows)
        f = self.flags(out)
        self.assertIn("unexpected_admin", f["A"])
        self.assertIn("user_is_admin", f["A"])
        self.assertNotIn("B", f)  # nothing flagged on B

    def test_extra_admins_derived_from_admins_list_not_admin_count(self):
        rows = [
            {"id": 1, "name": "OmittedCount", "site": "S", "admins": ["Administrator", "msp", "ops"]},
            {"id": 2, "name": "WrongCount", "site": "S", "admins": ["Administrator", "msp", "ops"], "admin_count": 2},
            {"id": 3, "name": "WithinLimit", "site": "S", "admins": ["Administrator", "msp"], "admin_count": 9},
        ]
        out = tally(self.rules, rows, "allowed_admins=Administrator,msp,ops")
        f = self.flags(out)
        self.assertIn("extra_admins", f["OmittedCount"])
        self.assertIn("extra_admins", f["WrongCount"])
        self.assertNotIn("WithinLimit", f)

    def test_allowed_list_from_set(self):
        rows = [{"id": 1, "name": "A", "site": "S", "admins": ["Administrator", "msp"]}]
        out = tally(self.rules, rows, "allowed_admins=Administrator,msp")
        self.assertEqual(out["flags"]["unexpected_admin"]["flagged"], 0)
        self.assertEqual(out["flags"]["unexpected_admin"]["clear"], 1)

    def test_domain_prefix_matches_bare_name(self):
        rows = [
            {"id": 1, "name": "A", "site": "S", "admins": ["CONTOSO\\jsmith", "PC2\\Administrator"]},
            {"id": 2, "name": "B", "site": "S", "admins": ["OTHER\\jsmith"]},
            {"id": 3, "name": "C", "site": "S", "admins": ["Administrator", "eve"]},
            {"id": 4, "name": "D", "site": "S", "admins": ["Administrator", "jsmith"], "logged_on_user": "CONTOSO\\JSmith"},
        ]
        out = tally(self.rules, rows, "allowed_admins=Administrator,CONTOSO\\jsmith")
        f = self.flags(out)
        self.assertNotIn("A", f)
        self.assertIn("unexpected_admin", f["B"])  # both sides carry a domain and they differ
        top = {r["label"]: r for r in out["top"]}
        self.assertEqual(top["B"]["not_allowed"]["unexpected_admin"], ["OTHER\\jsmith"])
        self.assertEqual(top["C"]["not_allowed"]["unexpected_admin"], ["eve"])
        self.assertIn("user_is_admin", f["D"])

    def test_unread_list_is_unknown_not_clear(self):
        rows = [{"id": 1, "name": "A", "site": "S"}]
        out = tally(self.rules, rows)
        self.assertEqual(out["flags"]["extra_admins"]["unknown"], 1)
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
    def test_every_skill_script_supports_help(self):
        scripts = sorted(ROOT.glob("*/*/scripts/*.py"))
        self.assertGreater(len(scripts), 0)
        for path in scripts:
            p = subprocess.run(
                [sys.executable, str(path), "--help"],
                stdin=subprocess.DEVNULL,
                capture_output=True,
                text=True,
                timeout=5,
            )
            self.assertEqual(p.returncode, 0, f"{path.relative_to(ROOT)} failed --help: {p.stderr}")
            self.assertTrue(p.stdout.strip(), f"{path.relative_to(ROOT)} printed empty --help")


class SpecConsistency(unittest.TestCase):
    def test_alert_to_resolution_spec_does_not_claim_delivery_health_creates_tickets(self):
        spec = (ROOT / "_tools" / "specs_q1_phase1.py").read_text()
        self.assertNotIn("drmm-alert-to-psa-delivery-health does", spec)


if __name__ == "__main__":
    unittest.main()
