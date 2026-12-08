"""Unit tests for the IT Glue and Close-out Sweep scripts. Run: python3 -m unittest discover -s tests"""
import unittest

from helpers import run

NOW = 1796601600000  # 7 Dec 2026 00:00 UTC
DAY = 86400000


class ConfigHygiene(unittest.TestCase):
    skill, script = "itglue-configuration-hygiene", "config_hygiene.py"

    def go(self, configs, rmm=(), **params):
        return run(self.skill, self.script, {"params": params, "configs": configs, "rmm": list(rmm)})

    @staticmethod
    def cfg(**k):
        c = {"org": "Acme", "id": 1, "name": "PC1", "type": "Laptop", "status": "Active", "serial": "SN1", "macs": [],
             "location": "HQ", "contact": "Jo"}
        c.update(k)
        return c

    def kinds(self, configs, rmm=(), **params):
        return [i["issue"] for i in self.go(configs, rmm, **params)["issues"]]

    def test_clean_config_has_no_issues(self):
        self.assertEqual(self.kinds([self.cfg()]), [])

    def test_empty(self):
        self.assertEqual(self.go([])["coverage"]["issues"], 0)

    def test_missing_identifier_on_required_type_only(self):
        self.assertEqual(self.kinds([self.cfg(serial=None)]), ["missing_identifier"])
        self.assertEqual(self.kinds([self.cfg(serial=None, type="Printer")]), [])

    def test_a_mac_counts_as_an_identifier(self):
        self.assertEqual(self.kinds([self.cfg(serial=None, macs=["AA:BB:CC:DD:EE:FF"])]), [])

    def test_duplicate_serial_reported_once_per_group(self):
        o = self.go([self.cfg(id=1, name="A", serial=" sn1 "), self.cfg(id=2, name="B", serial="SN1")])
        self.assertEqual([i["issue"] for i in o["issues"]], ["duplicate"])

    def test_same_serial_in_two_orgs_is_not_a_duplicate(self):
        self.assertEqual(self.kinds([self.cfg(org="A"), self.cfg(org="B", id=2)]), [])

    def test_duplicate_mac_ignores_punctuation_and_case(self):
        a = self.cfg(id=1, name="A", serial=None, macs=["aa:bb:cc:dd:ee:ff"])
        b = self.cfg(id=2, name="B", serial=None, macs=["AA-BB-CC-DD-EE-FF"])
        self.assertEqual(self.kinds([a, b]), ["duplicate"])

    def test_inactive_but_online(self):
        c = self.cfg(status="Archived")
        rmm = [{"hostname": "PC1", "site": "HQ", "online": True, "serial": "sn1", "macs": []}]
        self.assertEqual(self.kinds([c], rmm), ["inactive_but_online"])
        rmm[0]["online"] = False
        self.assertEqual(self.kinds([c], rmm), [])

    def test_inactive_matches_on_mac(self):
        c = self.cfg(status="Retired", serial=None, macs=["aa:bb:cc:dd:ee:ff"])
        rmm = [{"hostname": "PC1", "site": "HQ", "online": True, "serial": None, "macs": ["AA-BB-CC-DD-EE-FF"]}]
        self.assertEqual(self.kinds([c], rmm), ["inactive_but_online"])

    def test_no_location_and_no_contact(self):
        self.assertEqual(sorted(self.kinds([self.cfg(location=None, contact="")])), ["no_contact", "no_location"])

    def test_issue_order_puts_inactive_online_first(self):
        c = self.cfg(status="Archived", location=None)
        rmm = [{"hostname": "PC1", "site": "HQ", "online": True, "serial": "SN1", "macs": []}]
        self.assertEqual(self.kinds([c], rmm), ["inactive_but_online", "no_location"])

    def test_params_override(self):
        self.assertEqual(self.kinds([self.cfg(serial=None, type="Printer")], require_identifier_types=["printer"]), ["missing_identifier"])
        c = self.cfg(status="Decommissioned")
        rmm = [{"hostname": "PC1", "site": "HQ", "online": True, "serial": "SN1", "macs": []}]
        self.assertEqual(self.kinds([c], rmm, bad_statuses=["decommissioned"]), ["inactive_but_online"])


class DocLeague(unittest.TestCase):
    skill, script = "itglue-documentation-coverage-league", "doc_league.py"

    def go(self, orgs, orgs_total=None, **params):
        return run(self.skill, self.script, {"params": {"now_ms": NOW, **params}, "orgs_total": orgs_total, "orgs": orgs})

    @staticmethod
    def org(name, **k):
        o = {"name": name, "active": True, "documents": 5, "configurations": 5, "newest_update_ms": NOW - DAY, "read_complete": True}
        o.update(k)
        return o

    def test_empty(self):
        self.assertEqual(self.go([])["coverage"]["orgs_read"], 0)

    def test_ranking_by_total_then_name(self):
        o = self.go([self.org("B", documents=1), self.org("A", documents=1), self.org("C", documents=50)])
        self.assertEqual([r["org"] for r in o["most"]], ["C", "A", "B"])
        self.assertEqual([r["rank"] for r in o["most"]], [1, 2, 3])

    def test_org_with_nothing_is_in_none_not_most(self):
        o = self.go([self.org("Empty", documents=0, configurations=0, newest_update_ms=None), self.org("Full")])
        self.assertEqual([r["org"] for r in o["none"]], ["Empty"])
        self.assertEqual([r["org"] for r in o["most"]], ["Full"])

    def test_missing_counts_are_zero_and_org_with_none_is_not_stale(self):
        o = self.go([self.org("Blank", documents=None, configurations=None, newest_update_ms=None)])
        self.assertEqual((len(o["none"]), len(o["stale"])), (1, 0))

    def test_stale_by_cutoff(self):
        old = NOW - int(13 * 30.4375 * DAY)
        o = self.go([self.org("Old", newest_update_ms=old), self.org("New")])
        self.assertEqual([r["org"] for r in o["stale"]], ["Old"])
        self.assertEqual([r["org"] for r in self.go([self.org("Old", newest_update_ms=old)], stale_months=24)["stale"]], [])

    def test_docs_with_no_update_date_are_stale(self):
        self.assertEqual([r["org"] for r in self.go([self.org("NoDate", newest_update_ms=None)])["stale"]], ["NoDate"])

    def test_partial_reads_are_listed(self):
        o = self.go([self.org("Cut", read_complete=False), self.org("Whole")], orgs_total=10)
        self.assertEqual(o["partial"], ["Cut"])
        self.assertEqual((o["coverage"]["orgs_partial"], o["coverage"]["orgs_total"]), (1, 10))

    def test_totals(self):
        c = self.go([self.org("A"), self.org("B", documents=2, configurations=3)])["coverage"]
        self.assertEqual((c["documents"], c["configurations"]), (7, 8))


class CloseOut(unittest.TestCase):
    skill, script = "trifecta-close-out-sweep", "close_out.py"

    def go(self, items, **params):
        return run(self.skill, self.script, {"params": params, "items": list(items)})

    @staticmethod
    def item(uid="a1", **k):
        i = {"alert_uid": uid, "hostname": "H1", "site": "S", "monitor_type": "offline", "device_online": True,
             "metric_recovered": None, "patch_installed": None, "ticket_id": None, "ticket_open": None}
        i.update(k)
        return i

    def test_empty(self):
        self.assertEqual(self.go([])["coverage"]["alerts_read"], 0)

    def test_offline_needs_device_online(self):
        o = self.go([self.item(device_online=False), self.item("a2", device_online=None)])
        self.assertEqual(o["coverage"]["can_close"], 0)
        self.assertEqual([k["reason"] for k in o["keep"]], ["No proof the condition is over", "Device state not read"])

    def test_patch_needs_patch_installed(self):
        o = self.go([self.item(monitor_type="patch", device_online=True, patch_installed=None),
                     self.item("a2", monitor_type="patch", patch_installed=True)])
        self.assertEqual([r["alert_uid"] for r in o["batch"]], ["a2"])

    def test_other_types_need_metric_recovered(self):
        o = self.go([self.item(monitor_type="disk", metric_recovered=None), self.item("a2", monitor_type="disk", metric_recovered=False),
                     self.item("a3", monitor_type="cpu", metric_recovered=True)])
        self.assertEqual([r["alert_uid"] for r in o["batch"]], ["a3"])

    def test_online_device_does_not_close_a_disk_alert(self):
        self.assertEqual(self.go([self.item(monitor_type="disk", device_online=True)])["coverage"]["can_close"], 0)

    def test_ticket_note_only_with_a_ticket_that_is_not_closed(self):
        o = self.go([self.item("a1", ticket_id="T1", ticket_open=True), self.item("a2", ticket_id="T2", ticket_open=False),
                     self.item("a3", ticket_id=None)])
        acts = {r["alert_uid"]: r["actions"] for r in o["batch"]}
        self.assertEqual(acts["a1"], ["resolve_alert", "add_ticket_note"])
        self.assertEqual(acts["a2"], ["resolve_alert"])
        self.assertEqual(acts["a3"], ["resolve_alert"])
        self.assertEqual(o["coverage"]["with_ticket_note"], 1)

    def test_proof_names_the_read_time(self):
        o = self.go([self.item()], read_at="7 Dec 14:05")
        self.assertIn("7 Dec 14:05", o["batch"][0]["proof"])

    def test_batch_cap_and_next_batches(self):
        items = [self.item("a%02d" % n, hostname="H%02d" % n) for n in range(45)]
        o = self.go(items, batch_cap=20)
        self.assertEqual((len(o["batch"]), o["next_batches"]), (20, 2))
        self.assertEqual(self.go(items[:20], batch_cap=20)["next_batches"], 0)

    def test_groups(self):
        o = self.go([self.item("a1", hostname="H1"), self.item("a2", hostname="H1"), self.item("a3", hostname="H2", site="Other")])
        g = {(x["monitor_type"], x["site"]): x for x in o["groups"]}
        self.assertEqual((g[("offline", "S")]["alerts"], g[("offline", "S")]["devices"]), (2, ["H1"]))
        self.assertEqual(g[("offline", "Other")]["alerts"], 1)

    def test_every_write_is_only_proposed(self):
        o = self.go([self.item()])
        self.assertTrue(set(o["batch"][0]["actions"]) <= {"resolve_alert", "add_ticket_note"})


if __name__ == "__main__":
    unittest.main()
