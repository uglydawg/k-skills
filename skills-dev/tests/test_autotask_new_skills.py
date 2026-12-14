"""Unit tests for the three Autotask Skills of 13 Dec 2026. Run: python3 -m unittest discover -s tests"""
import unittest

from helpers import run

NOW = "2026-12-12T12:00:00Z"  # a Saturday


def person(i, active=True, licence="Professional", **k):
    return dict(id=i, firstName="P", lastName=str(i), isActive=active, licenseType={"value": 3, "label": licence}, **k)


class Timesheet(unittest.TestCase):
    def go(self, resources, entries, **params):
        return run("autotask-timesheet-gap-check", "timesheet_gaps.py",
                   {"now": NOW, "params": dict({"start": "2026-12-07", "end": "2026-12-13"}, **params), "resources": resources, "time_entries": entries})

    def entry(self, who, d, hours=8, created=None, notes="x", kind="ITServiceRequest"):
        return dict(resourceID={"id": who}, dateWorked=d + "T00:00:00.000Z", createDateTime=created or d + "T18:00:00.000Z", hoursWorked=hours, summaryNotes=notes, timeEntryType={"value": 2, "label": kind})

    def test_gaps(self):
        e = self.entry
        out = self.go([person(1), person(2), person(3), person(4, active=False), person(5, licence="API User"), person(6, hireDate="2026-12-10T00:00:00Z")],
                      [e(1, "2026-12-07"), e(1, "2026-12-08", 2), e(1, "2026-12-08", 2, notes=" "), e(1, "2026-12-09", created="2026-12-12T01:00:00Z"), e(1, "2026-12-10", 8, notes=None, kind="VacationTime"),
                       e(2, "2026-11-20"), e(4, "2026-12-07"), e(6, "2026-12-10"), e(6, "2026-12-11")])
        rows = {r["id"]: r for r in out["rows"]}
        self.assertEqual((out["window"]["end"], out["window"]["working_days"], set(rows)), ("2026-12-11", 5, {1, 2}))
        self.assertEqual((rows[1]["missing"], rows[1]["short"], rows[1]["late_entries"], rows[1]["blank_summaries"], rows[1]["leave_days"]),
                         (["2026-12-11"], [{"date": "2026-12-08", "hours": 4}], 1, 1, 1))
        self.assertEqual(rows[2]["missing_days"], 5)
        self.assertEqual((out["people"]["checked"], out["people"]["active_without_any_entry"], out["people"]["left_out_api_or_inactive"]), (3, 1, 2))
        self.assertEqual((out["verdict"]["code"], out["days_most_missed"], out["read"]["entries"]), ("missing", {}, 9))  # three people: too few for "most"

    def test_zone_holiday_and_empty(self):
        late = self.entry(1, "2026-12-09", created="2026-12-12T01:00:00Z")
        self.assertEqual(self.go([person(1)], [late], start="2026-12-09", end="2026-12-09", timezone="America/New_York")["verdict"]["code"], "clear")
        self.assertEqual(self.go([person(1)], [late], start="2026-12-09", end="2026-12-10", holidays=["2026-12-10"], late_days=3)["verdict"]["code"], "clear")
        self.assertEqual(self.go([person(1)], [])["verdict"]["code"], "nobody_logs")

    def test_named_person_and_days_most_missed(self):
        out = self.go([person(1), person(2)], [], people_ids=[1])
        self.assertEqual((out["verdict"]["code"], [r["id"] for r in out["rows"]], out["rows"][0]["missing_days"]), ("missing", [1], 5))
        e = self.entry
        out = self.go([person(i) for i in range(4)], [e(i, "2026-12-%02d" % d) for i in range(4) for d in range(7, 12) if d != 9 and (i, d) != (0, 10)])
        self.assertEqual(out["days_most_missed"], {"2026-12-09": 4})


class Margin(unittest.TestCase):
    def go(self, lines, **params):
        """lines: (contract, price, cost, end of period)"""
        cs = [dict(id=i, contractID={"id": c}, serviceID={"id": i}) for i, (c, *_) in enumerate(lines)]
        units = [dict(contractServiceID={"id": i}, units=2, price=pr, cost=co, startDate="2026-12-01T00:00:00Z", endDate=end) for i, (_, pr, co, end) in enumerate(lines) if end]
        contracts = [dict(id=1, contractName="C", companyID={"id": 1, "name": "Acme"}, status={"value": 1, "label": "Active"}), dict(id=2, status={"value": 0, "label": "Inactive"})]
        return run("autotask-recurring-service-margin-check", "service_margin.py", {"params": params, "contracts": contracts, "contract_services": cs, "units": units, "services": [dict(id=0, name="Backup")]})

    def test_kinds_and_months(self):
        dec, qtr = "2026-12-31T00:00:00Z", "2027-02-28T00:00:00Z"
        out = self.go([(1, 300, 600, qtr), (1, 50, 50, dec), (1, 100, 90, dec), (1, 100, 20, dec), (1, 500, 0, dec), (1, 0, 10, dec), (2, 1, 9, dec), (1, 1, 1, None)])
        self.assertEqual([(r["line_id"], r["kind"], r["margin_month"], r["margin_pct"]) for r in out["rows"]],
                         [(0, "below_cost", -100, -100), (5, "below_cost", -10, None), (1, "at_cost", 0, 0), (2, "under_floor", 10, 10)])
        self.assertEqual((out["loss_month"], out["price_month_without_cost"], out["rows"][0]["service"]), (110, 500, "Backup"))
        self.assertEqual([out["lines"][k] for k in ("ok", "cost_not_recorded", "no_current_period", "outside_scope_or_inactive")], [1, 1, 1, 1])
        self.assertEqual(out["lines"]["no_cost_and_no_price"], 0)
        self.assertEqual((out["companies"][0]["flagged_lines"], out["verdict"]["code"]), (4, "below_cost"))

    def test_verdicts(self):
        dec = "2026-12-31T00:00:00Z"
        self.assertEqual(self.go([(1, 100, 90, dec)], margin_floor=5)["verdict"]["code"], "clear")
        self.assertEqual(self.go([(1, 100, 50, dec), (1, 0, 0, dec)])["companies"], [{"company": "Acme", "flagged_lines": 0, "price_month": 100, "cost_month": 50, "margin_pct": 50}])
        self.assertEqual(self.go([(1, 0, 0, dec)])["lines"]["no_cost_and_no_price"], 1)
        self.assertEqual(self.go([(1, 100, 90, dec)])["verdict"]["code"], "thin")
        self.assertEqual(self.go([(1, 100, 50, dec), (1, 100, 0, dec)])["verdict"]["code"], "clear_but_costs_missing")
        self.assertEqual(self.go([(1, 100, 0, dec)])["verdict"]["code"], "cost_not_recorded")
        self.assertEqual(self.go([])["verdict"]["code"], "no_lines")


class Workload(unittest.TestCase):
    def go(self, tickets, tasks=(), **params):
        return run("autotask-technician-workload-balance", "workload.py",
                   {"now": NOW, "params": params, "resources": [person(1), person(2), person(3), person(4, active=False), person(5, licence="API User")], "tickets": tickets, "tasks": list(tasks)})

    def ticket(self, who, **k):
        return dict(assignedResourceID=who and {"id": who, "name": "P %d" % who}, createDate="2026-12-02T12:00:00Z", queueID={"value": 1, "label": "Triage"}, **k)

    def test_heavy_unassigned_and_inactive(self):
        t = self.ticket
        task = lambda who, left, end: dict(assignedResourceID=who and {"id": who}, remainingHours=left, endDateTime=end)
        out = self.go([t(1, dueDateTime="2026-12-11T00:00:00Z")] + [t(1)] * 6 + [t(2)] * 2 + [t(None)] * 3 + [t(4)],
                      [task(3, 61, "2026-12-25T00:00:00Z"), task(3, 99, "2026-12-26T00:00:00Z"), task(2, 5, "2026-12-01T00:00:00Z"), task(2, None, None)])
        rows = {r["id"]: r for r in out["rows"]}
        self.assertEqual({i: r["why"] for i, r in rows.items()}, {1: ["tickets"], 2: [], 3: ["task_hours"]})
        self.assertEqual((out["heavy_from"]["tickets"], out["heavy_from"]["task_hours_due"]), (6.75, 60))
        self.assertEqual((rows[1]["overdue_tickets"], rows[1]["oldest_ticket_days"], rows[2]["overdue_task_hours"], rows[2]["no_date_tasks"], rows[2]["tasks_without_hours"]), (1, 10, 5, 1, 1))
        self.assertEqual((out["unassigned"]["open_tickets"], out["unassigned"]["tickets_by_queue"], [x["id"] for x in out["owner_inactive_or_unknown"]]), (3, {"Triage": 3}, [4]))
        self.assertEqual(out["verdict"]["code"], "heavy")

    def test_other_verdicts(self):
        self.assertEqual(self.go([self.ticket(1)] * 9)["verdict"]["code"], "balanced")  # one owner: nobody to compare with
        self.assertEqual(self.go([self.ticket(None)])["verdict"]["code"], "unassigned")
        task = dict(assignedResourceID=None, remainingHours=5, endDateTime="2026-12-12T00:00:00Z")
        self.assertEqual(self.go([], [task])["verdict"]["code"], "unassigned")  # unowned tasks count too
        late = lambda zone: run("autotask-technician-workload-balance", "workload.py", {"now": "2026-12-13T01:00:00Z", "params": {"timezone": zone}, "resources": [], "tickets": [], "tasks": [task]})["unassigned"]
        self.assertEqual((late("America/New_York")["overdue_tasks"], late("UTC")["overdue_tasks"]), (0, 1))
        out = self.go([])
        self.assertEqual((out["verdict"]["code"], out["people"]["active_without_open_work"]), ("no_work", 3))


if __name__ == "__main__":
    unittest.main()
