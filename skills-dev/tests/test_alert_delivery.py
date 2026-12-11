"""Unit tests for drmm-alert-to-psa-delivery-health/scripts/alert_delivery.py. Run: python3 -m unittest discover -s tests"""
import unittest

from helpers import run


def alert(uid, actions, priority="Critical", ticket=None, site="Lab West", resolved=False, ts=1788000000000, mon="comp_script_ctx"):
    return {"alertUid": uid, "actions": actions, "priority": priority, "ticketNumber": ticket, "resolved": resolved,
            "timestamp": ts, "monitor_type": mon, "source": {"device_name": "H" + uid, "site_uid": "u-" + site, "site_name": site}}


def go(alerts, sites=None, **params):
    return run("drmm-alert-to-psa-delivery-health", "alert_delivery.py",
               {"pages": {"read": 1, "complete": True}, "alerts": alerts, "sites": sites or {}, "params": params})


class AlertDelivery(unittest.TestCase):
    def test_ticket_states(self):
        out = go([alert("1", ["TICKET_PENDING", "TICKET_CREATED"], ticket="T1"),
                  alert("2", ["TICKET_PENDING", "TICKET_CREATION_ERROR"]),
                  alert("3", ["TICKET_PENDING"]),
                  alert("4", ["COMPONENT"])])
        self.assertEqual(out["delivery"], {"ticketed": 1, "ticket_pending": 1, "ticket_failed": 1, "no_ticket_rule": 1})
        self.assertEqual([r["alert_uid"] for r in out["review"]], ["2", "3", "4"])

    def test_webhook_states(self):
        out = go([alert("1", ["WEBHOOK_EXECUTED"], ticket="T"), alert("2", ["WEBHOOK_EXECUTED", "WEBHOOK_EXECUTION_ERROR"], ticket="T"),
                  alert("3", ["WEBHOOK_EXECUTION_ERROR", "WEBHOOK_EXECUTION_ERROR"], ticket="T"), alert("4", [], ticket="T")])
        self.assertEqual(out["webhooks"], {"ok": 1, "some_failed": 1, "all_failed": 1, "none": 1})
        self.assertIn("webhook errors on 2 of 4", out["verdict"]["text"])

    def test_review_open_only_priority_then_oldest(self):
        out = go([alert("low", [], priority="Low"), alert("res", [], resolved=True),
                  alert("hi", [], priority="High", ts=1), alert("crit-new", [], ts=9), alert("crit-old", [], ts=5)])
        self.assertEqual([r["alert_uid"] for r in out["review"]], ["crit-old", "crit-new", "hi"])
        self.assertEqual(out["coverage"]["by_status"], {"open": 4, "resolved": 1})

    def test_duplicates_and_clear(self):
        a = alert("1", ["TICKET_CREATED", "WEBHOOK_EXECUTED"], ticket="T")
        out = go([a, a])
        self.assertEqual(out["coverage"]["duplicates_skipped"], 1)
        self.assertEqual(out["verdict"]["code"], "clear")
        self.assertEqual(go([])["verdict"]["code"], "no_alerts")

    def test_sites_ranked_by_failures(self):
        out = go([alert(str(i), [], site="Big", ticket="T") for i in range(4)] + [alert("x", ["TICKET_CREATION_ERROR"], site="Small")])
        self.assertEqual(out["sites"][0]["site"], "Small")

    def test_renamed_site_uses_current_name(self):
        out = go([alert("1", [], site="Old Name"), alert("2", [], site="Old Name")], sites={"u-Old Name": "New Name"})
        self.assertEqual([(s["site"], s["alerts"]) for s in out["sites"]], [("New Name", 2)])
        self.assertEqual(out["review"][0]["site"], "New Name")


if __name__ == "__main__":
    unittest.main()
