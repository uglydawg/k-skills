"""Unit tests for the bundled Autotask scripts. Run: python3 -m unittest discover -s tests"""
import unittest

from helpers import run

NOW = "2026-12-07T19:05:00Z"
PRIOS = ["Critical", "High", "Medium", "Low"]


class AsOf(unittest.TestCase):
    """All three scripts print the header time in the chosen zone."""
    SCRIPTS = [("autotask-ticket-triage-and-routing", "triage_rank.py"),
               ("autotask-stale-and-waiting-ticket-sweep", "stale_rank.py"),
               ("autotask-repeat-contact-and-duplicate-ticket-finder", "dup_find.py")]

    def cov(self, skill, script, zone):
        params = {"timezone": zone} if zone else {}
        return run(skill, script, {"params": params, "now": NOW, "tickets": []})["coverage"]

    def test_zones(self):
        for skill, script in self.SCRIPTS:
            with self.subTest(script=script):
                self.assertEqual(self.cov(skill, script, "America/New_York")["as_of"], "7 Dec 2026 14:05 EST")
                self.assertEqual(self.cov(skill, script, "Europe/Stockholm")["as_of"], "7 Dec 2026 20:05 CET")
                self.assertEqual(self.cov(skill, script, None)["as_of"], "7 Dec 2026 19:05 UTC")

    def test_bad_zone_falls_back_and_says_so(self):
        for skill, script in self.SCRIPTS:
            with self.subTest(script=script):
                c = self.cov(skill, script, "Bad/Zone")
                self.assertEqual(c["as_of"], "7 Dec 2026 19:05 UTC")
                self.assertIn("not found", c["timezone_note"])


class Triage(unittest.TestCase):
    skill, script = "autotask-ticket-triage-and-routing", "triage_rank.py"

    def go(self, tickets, history=(), **params):
        return run(self.skill, self.script, {"params": params, "now": NOW, "priorities": PRIOS,
                                             "tickets": tickets, "history": list(history)})["proposals"]

    @staticmethod
    def ticket(**k):
        t = {"number": "T1", "title": "Printer offline", "description": "", "company": "Acme", "status": "New", "priority": "Medium",
             "queue": None, "issue_type": None, "sub_issue_type": None, "owner": None, "ci": None, "device_online": None, "due": None}
        t.update(k)
        return t

    @staticmethod
    def hist(n, **k):
        h = {"number": n, "company": "Acme", "title": "Printer offline", "queue": "Service Desk", "issue_type": "Hardware",
             "sub_issue_type": "Printer", "owner": "Jo", "is_open": False, "resolution": "Restarted the spooler", "ci": None}
        h.update(k)
        return h

    def test_proposal_from_history(self):
        p = self.go([self.ticket()], [self.hist("H1"), self.hist("H2"), self.hist("H3")])[0]
        self.assertEqual(p["proposed"]["queue"]["value"], "Service Desk")
        self.assertEqual(p["similar_resolved"], 3)
        self.assertEqual(p["confidence"], "high")

    def test_other_company_history_is_ignored(self):
        p = self.go([self.ticket()], [self.hist("H1", company="Other"), self.hist("H2", company="Other")])[0]
        self.assertEqual(p["similar_found"], 0)
        self.assertIsNone(p["proposed"]["queue"])

    def test_support_below_minimum_proposes_nothing(self):
        p = self.go([self.ticket()], [self.hist("H1")])[0]
        self.assertIsNone(p["proposed"]["queue"])
        self.assertEqual(p["confidence"], "low")

    def test_description_does_not_drive_similarity(self):
        t = self.ticket(title="Zebra", description="printer offline spooler")
        self.assertEqual(self.go([t], [self.hist("H1"), self.hist("H2")])[0]["similar_found"], 0)

    def test_urgent_words_match_whole_words_only(self):
        t = self.ticket(title="Download is slow")
        self.assertEqual(self.go([t])[0]["urgency_signals"], [])
        t = self.ticket(title="Server is down")
        self.assertTrue(self.go([t])[0]["urgency_signals"])

    def test_extra_urgent_words_add_to_defaults(self):
        t = self.ticket(title="Server is down and the foo broke")
        sig = self.go([t], urgent_words=["foo"])[0]["urgency_signals"][0]
        self.assertIn("down", sig)
        self.assertIn("foo", sig)

    def test_escalation_needs_enough_signals(self):
        t = self.ticket(title="Server is down", device_online=False)
        self.assertEqual(self.go([t])[0]["proposed_priority"]["to"], "High")
        self.assertIsNone(self.go([t], escalate_at=3)[0]["proposed_priority"])

    def test_top_priority_cannot_escalate(self):
        t = self.ticket(title="Server is down", device_online=False, priority="Critical")
        self.assertIsNone(self.go([t])[0]["proposed_priority"])

    def test_due_within_24_hours_is_a_signal(self):
        t = self.ticket(due="2026-12-08T10:00:00Z")
        self.assertIn("Due within 24 hours or already past due", self.go([t])[0]["urgency_signals"])

    def test_empty_tickets(self):
        self.assertEqual(self.go([]), [])


class Stale(unittest.TestCase):
    skill, script = "autotask-stale-and-waiting-ticket-sweep", "stale_rank.py"

    def go(self, tickets, **params):
        return run(self.skill, self.script, {"params": params, "now": NOW, "priorities": PRIOS, "tickets": tickets})

    @staticmethod
    def ticket(**k):
        t = {"number": "T1", "title": "x", "company": "Acme", "status": "In Progress", "priority": "Medium", "owner": "Jo",
             "created": "2026-11-01T00:00:00Z", "last_activity": "2026-12-01T00:00:00Z", "due": None, "is_complete": False,
             "last_note_by": "technician", "last_note_excerpt": None}
        t.update(k)
        return t

    def kinds(self, *tickets, **params):
        return [i["kind"] for i in self.go(list(tickets), **params)["items"]]

    def test_quiet_owner(self):
        self.assertEqual(self.kinds(self.ticket()), ["owner_silent"])

    def test_recent_activity_is_not_quiet(self):
        self.assertEqual(self.kinds(self.ticket(last_activity="2026-12-07T10:00:00Z")), [])

    def test_unassigned(self):
        self.assertEqual(self.kinds(self.ticket(owner=None)), ["unassigned"])

    def test_complete_tickets_are_skipped(self):
        o = self.go([self.ticket(is_complete=True)])
        self.assertEqual((o["items"], o["coverage"]["open_checked"]), ([], 0))

    def test_customer_replied_status_is_customer_waiting_on_us(self):
        self.assertEqual(self.kinds(self.ticket(status="Customer Replied")), ["customer_waiting_on_us"])

    def test_waiting_customer_uses_shorter_limit(self):
        t = self.ticket(status="Waiting Customer", last_activity="2026-12-05T00:00:00Z")
        self.assertEqual(self.kinds(t), ["waiting_customer"])
        self.assertEqual(self.kinds(t, waiting_days=5), [])

    def test_waiting_vendor(self):
        self.assertEqual(self.kinds(self.ticket(status="Waiting Vendor")), ["waiting_vendor"])

    def test_overdue_beats_owner_silent_after_a_day(self):
        t = self.ticket(last_activity="2026-12-06T10:00:00Z", due="2026-12-07T10:00:00Z")
        self.assertEqual(self.kinds(t), ["overdue"])

    def test_missing_last_activity_falls_back_to_created(self):
        self.assertEqual(self.kinds(self.ticket(last_activity=None)), ["owner_silent"])

    def test_customer_waiting_sorts_first(self):
        o = self.go([self.ticket(number="A"), self.ticket(number="B", status="Customer Replied")])
        self.assertEqual([i["number"] for i in o["items"]], ["B", "A"])

    def test_empty(self):
        self.assertEqual(self.go([])["coverage"]["quiet_items"], 0)


class Duplicates(unittest.TestCase):
    skill, script = "autotask-repeat-contact-and-duplicate-ticket-finder", "dup_find.py"

    def go(self, tickets, **params):
        return run(self.skill, self.script, {"params": params, "now": NOW, "tickets": tickets})

    @staticmethod
    def ticket(n, **k):
        t = {"number": n, "title": "VPN not connecting", "company": "Acme", "contact": "Jo", "ci": None, "status": "New",
             "is_open": True, "created": "2026-12-05T10:00:00Z", "owner": None, "note_count": 0}
        t.update(k)
        return t

    def test_similar_open_tickets_group(self):
        g = self.go([self.ticket("A"), self.ticket("B")])["duplicate_groups"]
        self.assertEqual(len(g), 1)
        self.assertEqual(sorted([g[0]["keep"]] + g[0]["merge"]), ["A", "B"])

    def test_different_devices_do_not_group(self):
        o = self.go([self.ticket("A", ci="1"), self.ticket("B", ci="2")])
        self.assertEqual(o["duplicate_groups"], [])

    def test_companies_are_never_mixed(self):
        o = self.go([self.ticket("A"), self.ticket("B", company="Other")])
        self.assertEqual(o["duplicate_groups"], [])

    def test_outside_dup_window_does_not_group(self):
        o = self.go([self.ticket("A"), self.ticket("B", created="2026-11-20T10:00:00Z")])
        self.assertEqual(o["duplicate_groups"], [])

    def test_closed_tickets_are_not_duplicate_candidates(self):
        o = self.go([self.ticket("A"), self.ticket("B", is_open=False)])
        self.assertEqual(o["duplicate_groups"], [])

    def test_keeper_prefers_owned_ticket(self):
        g = self.go([self.ticket("A"), self.ticket("B", owner="Sam")])["duplicate_groups"][0]
        self.assertEqual(g["keep"], "B")

    def test_repeat_contact(self):
        ts = [self.ticket(n, created="2026-12-0%dT10:00:00Z" % i, is_open=False) for i, n in enumerate("ABC", 1)]
        r = self.go(ts)["repeat_contacts"]
        self.assertEqual((len(r), r[0]["count"]), (1, 3))

    def test_no_contact_means_no_repeat_or_open_load(self):
        o = self.go([self.ticket(n, contact=None) for n in "ABCD"])
        self.assertEqual((o["repeat_contacts"], o["open_load"]), ([], []))

    def test_open_load(self):
        o = self.go([self.ticket(n, title="Different %s" % n) for n in "ABC"])
        self.assertEqual(o["open_load"], [{"company": "Acme", "contact": "Jo", "open": 3}])

    def test_empty(self):
        self.assertEqual(self.go([])["coverage"]["tickets_read"], 0)


if __name__ == "__main__":
    unittest.main()
