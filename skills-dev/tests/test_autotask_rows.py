"""Unit tests for _shared/scripts/autotask_rows.py with each Skill's own rules. Run: python3 -m unittest discover -s tests"""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from helpers import ROOT

NOW = "2026-12-13T12:00:00Z"
STATUS = {"value": 8, "label": "In Progress"}


def go(skill, kind, raw, *params):
    """(rows by id, tally output)"""
    base = ROOT / "autotask" / skill
    with tempfile.TemporaryDirectory() as d:
        data, rows = Path(d, "raw.json"), Path(d, "rows.json")
        data.write_text(json.dumps(raw))
        py = lambda *a: subprocess.run([sys.executable, *map(str, a)], capture_output=True, text=True, check=True).stdout
        rows.write_text(py(base / "scripts/autotask_rows.py", kind, "--data", data, "--now", NOW))
        out = json.loads(py(base / "scripts/tally.py", "--rules", base / "references/rules.json", "--data", rows, "--now", NOW, *params))
        return {r["id"]: r for r in json.loads(rows.read_text())["rows"]}, out


def flagged(out):
    return {x["key"]: x["flags"] for x in out["top"]}


def note(tid, at, kind="Task Detail", **who):
    return dict(ticketID={"id": tid}, createDateTime=at, noteType={"value": 1, "label": kind}, **who)


class Reply(unittest.TestCase):
    def go(self, raw):
        return go("autotask-customer-reply-drafting", "reply", raw)

    def test_who_spoke_last(self):
        tickets = [dict(id=i, status=STATUS, companyID={"id": 1, "name": "Acme"}, contactID={"id": 9}, firstResponseDateTime="2026-12-10T00:00:00Z", firstResponseDueDateTime="2026-12-10T01:00:00Z") for i in (1, 2, 3)]
        tickets.append(dict(id=4, status={"value": 19, "label": "Customer Replied"}, lastActivityDate="2026-12-13T02:00:00Z"))
        notes = [note(1, "2026-12-12T00:00:00Z", createdByContactID={"id": 9}), note(1, "2026-12-13T00:00:00Z", "RMM Note", creatorResourceID={"id": 2}),
                 note(2, "2026-12-12T00:00:00Z", createdByContactID={"id": 9}), note(2, "2026-12-13T00:00:00Z", creatorResourceID={"id": 2})]
        rows, out = self.go({"tickets": tickets, "notes": notes})
        self.assertEqual([(rows[i]["newest_note_by"], rows[i]["waiting_hours"]) for i in (1, 2, 3, 4)], [("customer", 36.0), ("technician", 0), ("nobody", 0), ("customer", 10.0)])
        self.assertEqual(flagged(out), {1: ["customer_last", "waiting_long"], 4: ["customer_last"]})

    def test_response_due_only_when_none_sent(self):
        t = lambda i, due="2026-12-13T14:00:00Z", **k: dict(dict(id=i, status=STATUS, firstResponseDueDateTime=due, contactID={"id": 9}, companyID={"id": 1}), **k)
        rows, out = self.go({"tickets": [t(1), t(2, "2026-12-13T02:00:00Z"), t(3, "2026-12-12T02:00:00Z"), t(4, contactID=None), t(5, companyID={"id": 0}), t(6, "2026-12-14T14:00:00Z")]})
        self.assertIsNone(rows[1]["newest_note_by"])
        self.assertEqual(flagged(out), {3: ["response_late"], 2: ["response_late"], 1: ["response_due"], 4: ["no_contact"], 5: ["no_contact"]})
        self.assertEqual([x["key"] for x in out["top"]][:3], [3, 2, 1])  # longest late first
        self.assertEqual(out["flags"]["customer_last"]["unknown"], 6)


class Resolution(unittest.TestCase):
    def test_flags_and_unread_lists(self):
        t = dict(id=1, createDate="2026-12-01T00:00:00Z", completedDate="2026-12-10T00:00:00Z", resolution=" ")
        _, out = go("autotask-resolution-note-writer", "resolution", {"tickets": [t], "notes": [note(1, "2026-12-02T00:00:00Z", creatorResourceID={"id": 2})], "time_entries": []})
        self.assertEqual(flagged(out), {1: ["no_resolution", "no_time", "stale"]})
        _, out = go("autotask-resolution-note-writer", "resolution", {"tickets": [dict(t, resolution="Replaced disk")]})
        self.assertEqual(flagged(out), {1: ["thin_resolution"]})
        self.assertEqual([out["flags"][f]["unknown"] for f in ("no_time", "stale", "no_person_note")], [1, 1, 1])
        rows, out = go("autotask-resolution-note-writer", "resolution", {"tickets": [dict(t, resolution="Replaced the disk and restored data")], "notes": [], "time_entries": [dict(ticketID={"id": 1})]})
        self.assertEqual((flagged(out), rows[1]["notes_by_people"]), ({1: ["no_person_note"]}, 0))


class Billing(unittest.TestCase):
    def test_flags_company_and_sum(self):
        e = lambda i, **k: dict(dict(id=i, dateWorked="2026-12-12T00:00:00Z", hoursWorked=2, hoursToBill=2, isNonBillable=False, contractID={"id": 5}, ticketID={"id": 1}), **k)
        raw = {"time_entries": [e(1), e(2, contractID=None, ticketID=None, taskID={"id": 7}), e(3, dateWorked="2026-12-01T00:00:00Z"), e(4, hoursToBill=0),
                                e(5, isNonBillable=True, contractID=None, hoursToBill=0), e(6, contractID={"id": 6}), e(7, contractID={"id": 99}), e(8, hoursToBill=0.5)],
               "contracts": [dict(id=5, endDate="2027-01-01T00:00:00Z"), dict(id=6, endDate="2026-11-30T00:00:00Z")],
               "tickets": [dict(id=1, title="T", companyID={"id": 1, "name": "Acme"})], "tasks": [dict(id=7, projectID={"id": 8})], "projects": [dict(id=8, projectName="P", companyID={"id": 2, "name": "Beta"})]}
        rows, out = go("autotask-billing-checks", "billing", raw)
        self.assertEqual(flagged(out), {2: ["no_contract"], 3: ["not_approved"], 4: ["nothing_to_bill"], 6: ["expired_contract"], 8: ["billed_short"]})
        self.assertEqual((rows[2]["company"], rows[2]["summary"]), ("Beta", "P"))
        self.assertEqual(out["flags"]["expired_contract"]["unknown"], 1)
        self.assertEqual((out["sum"]["all"], out["sum"]["flagged"]), (16, 10))


class Contract(unittest.TestCase):
    def test_renewal_and_block_usage(self):
        c = lambda i, kind="Block Hours", **k: dict(dict(id=i, contractName="C%d" % i, contractType={"value": 4, "label": kind}, startDate="2026-01-01T00:00:00Z", endDate="2027-12-31T00:00:00Z", estimatedHours=0), **k)
        raw = {"contracts": [c(1), c(2), c(3, "Recurring Service", endDate="2026-12-31T00:00:00Z"), c(4, "Recurring Service", endDate="2026-12-31T00:00:00Z", renewedContractID={"id": 9}), c(5, "Recurring Service", endDate=None), c(6, "Recurring Service", endDate="2026-12-12T00:00:00Z")],
               "time_entries": [dict(contractID={"id": i}, dateWorked=d, hoursWorked=6) for i in (1, 2) for d in ("2025-06-01T00:00:00Z", "2026-06-01T00:00:00Z", "2026-07-01T00:00:00Z")], "block_hours": {"1": 10}}
        rows, out = go("autotask-contract-usage-and-renewal-watch", "contract", raw)
        self.assertEqual(flagged(out), {1: ["high_usage", "overage"], 3: ["ending"], 5: ["no_end"], 6: ["ended"]})
        self.assertEqual((rows[2]["hours_used"], rows[3]["hours_used"]), (12, None))
        self.assertEqual((rows[1]["usage_pct"], rows[1]["hours_left"], rows[2]["usage_pct"], rows[3]["days_to_end"]), (120.0, -2, None, 18))
        self.assertEqual(out["flags"]["high_usage"]["unknown"], 1)


class Project(unittest.TestCase):
    def test_flags(self):
        p = lambda i, **k: dict(dict(id=i, projectName="P%d" % i, estimatedTime=10, actualHours=5, endDateTime="2027-01-01T00:00:00Z", laborEstimatedRevenue=0, laborEstimatedCosts=0), **k)
        task = dict(projectID={"id": 1}, status={"value": 1, "label": "New"}, endDateTime="2026-12-01T00:00:00Z")
        raw = {"projects": [p(1), p(2, actualHours=11), p(3, laborEstimatedRevenue=100, laborEstimatedCosts=80), p(4, estimatedTime=0, endDateTime="2026-12-12T00:00:00Z"), p(5), p(6, actualHours=0, endDateTime="2026-12-12T00:00:00Z")],
               "tasks": [task, dict(task, projectID={"id": 5}, status={"value": 5, "label": "Complete"}), dict(task, projectID={"id": 5}, endDateTime="2026-12-13T00:00:00Z")]}
        rows, out = go("autotask-project-margin-check", "project", raw)
        self.assertEqual(flagged(out), {1: ["overdue_tasks"], 2: ["over_hours"], 3: ["low_margin"], 4: ["past_end"], 6: ["past_end", "idle"]})
        self.assertEqual(out["top"][0]["key"], 2)  # over its estimate comes before more, but lesser, flags
        self.assertEqual((rows[3]["planned_margin_pct"], rows[1]["planned_margin_pct"], rows[4]["hours_pct_of_estimate"]), (20.0, None, None))


class Sla(unittest.TestCase):
    def test_targets_and_history(self):
        t = lambda i, **k: dict(dict(id=i, firstResponseDateTime="2026-12-01T01:00:00Z", firstResponseDueDateTime="2026-12-01T01:00:00Z", resolvedDateTime="2026-12-02T00:00:00Z", resolvedDueDateTime="2026-12-03T00:00:00Z"), **k)
        h = lambda action, detail: dict(ticketID={"id": 2}, action=action, detail=detail)
        raw = {"tickets": [t(1), t(2, resolvedDateTime="2026-12-03T05:00:00Z"), t(3, firstResponseDateTime=None), t(4, firstResponseDueDateTime=None, resolvedDueDateTime=None), t(5, firstResponseDateTime="2026-12-02T00:00:00Z")],
               "history": [h("Status Changed", "Status changed from New\r\nTime in status:  22m to Waiting Customer"), h("Status Changed", "Status changed from Waiting Customer\r\nTime in status: 1d 2h 30m to Complete"),
                           h("Status Changed", "Status changed from Complete\r\nTime in status:  0m to In Progress"), h("Primary Resource Changed", "Primary Resource changed from [none selected] to A"),
                           h("Primary Resource Changed", "Primary Resource changed from A to B")]}
        rows, out = go("autotask-sla-forensics", "sla", raw)
        self.assertEqual(flagged(out), {2: ["resolution_missed", "reopened"], 3: ["response_missed"], 5: ["response_missed", "response_at_close"]})
        self.assertEqual((rows[5]["worst_late_hours"], rows[2]["worst_late_hours"]), (23.0, 5.0))
        self.assertEqual([rows[2][k] for k in ("resolution_late_hours", "reassignments", "longest_status", "longest_status_hours")], [5.0, 1, "Waiting Customer", 26.5])
        self.assertEqual((rows[4]["missed"], rows[3]["reopened"], out["flags"]["reopened"]["unknown"]), (None, None, 3))


if __name__ == "__main__":
    unittest.main()
