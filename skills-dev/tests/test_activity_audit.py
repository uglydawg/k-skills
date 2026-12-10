"""Unit tests for drmm-account-change-and-activity-audit/scripts/activity_audit.py. Run: python3 -m unittest discover -s tests"""
import unittest

from helpers import run

WINDOW = {"from": "2026-12-08T00:00:00Z", "to": "2026-12-09T00:00:00Z"}


def user(action="login", cat="account", actor="tech@example.com", date=1796699554.117, ip="34.231.104.171", src="WEB", extra=""):
    s = ('{"data.source":"%s","entity":"user","event.action":"%s","event.category":"%s","source.forwarded_ip":"%s",%s"uid":"x"…'
         % (src, action, cat, ip, extra))
    return {"entity": "USER", "category": cat, "action": action, "date": date, "hostname": None, "actor": actor,
            "summary": s, "has_output": False}


def device(host="CAIT-AZ-SQL", site="Azure", cat="agent", action="offline_task", date=1796701662.536):
    return {"entity": "DEVICE", "category": cat, "action": action, "date": date, "hostname": host, "site": site,
            "summary": '{"device.hostname":"%s","device.uid":"u","entity":"device"…' % host, "has_output": True}


API_KEYS = user("generate.api.keys", "user", date=1796699608.437,
                extra='"data.api_component_level":"SUPER","data.user_name":"tech@example.com",')


class ActivityAudit(unittest.TestCase):
    def go(self, activity=(), complete=True, **params):
        return run("drmm-account-change-and-activity-audit", "activity_audit.py",
                   {"params": params, "scope": "account", "window": WINDOW,
                    "pages": {"read": 1, "complete": complete}, "activity": list(activity)})

    def test_empty(self):
        o = self.go()
        self.assertEqual(o["verdict"]["code"], "no_rows")
        self.assertEqual(o["coverage"]["rows_read"], 0)

    def test_actor_rollup_counts_ips_not_values(self):
        o = self.go([user(), user(date=1796740000.0, ip="10.1.1.1", src="k1"), API_KEYS])
        a = o["actors"][0]
        self.assertEqual((a["actor"], a["rows"], a["distinct_source_ips"]), ("tech@example.com", 3, 2))
        self.assertEqual(a["sources"], {"web": 2, "k1": 1})
        self.assertEqual(a["first"], "2026-12-08T03:12:34Z")
        self.assertNotIn("34.231.104.171", str(o))
        self.assertNotIn("10.1.1.1", str(o))

    def test_api_key_flagged_with_target_and_detail(self):
        o = self.go([user(), API_KEYS])
        self.assertEqual(o["verdict"]["code"], "flagged")
        f = o["flagged"]
        self.assertEqual(len(f), 1)
        self.assertEqual(f[0]["action"], "user.generate.api.keys")
        self.assertEqual(f[0]["target"], "tech@example.com")
        self.assertEqual(f[0]["detail"]["data.api_component_level"], "SUPER")
        self.assertNotIn("data.user_name", f[0]["detail"])

    def test_login_and_device_noise_not_flagged(self):
        o = self.go([user(), user("logout"), device(), device(cat="job", action="deployment")])
        self.assertEqual(o["verdict"]["code"], "nothing_flagged")
        self.assertEqual(o["devices"][0], {"hostname": "CAIT-AZ-SQL", "site": "Azure", "rows": 2, "top_action": "agent.offline_task"})

    def test_custom_flag_terms(self):
        o = self.go([user(), device(cat="job", action="deployment")], flag_terms=["job."])
        self.assertEqual([x["action"] for x in o["flagged"]], ["job.deployment"])
        self.assertIsNone(o["flagged"][0]["actor"])

    def test_flagged_newest_first(self):
        o = self.go([API_KEYS, user("delete", "user", date=1796750000.0)])
        self.assertEqual([x["action"] for x in o["flagged"]], ["user.delete", "user.generate.api.keys"])

    def test_partial_read_window(self):
        o = self.go([device(date=1796700000.0), device(date=1796731200.0)], complete=False)
        w = o["coverage"]["window_read"]
        self.assertEqual((w["to"], w["hours"]), ("2026-12-08T12:00:00Z", 12.0))
        self.assertEqual(o["coverage"]["window_requested"]["hours"], 24.0)

    def test_action_counts_and_sites(self):
        o = self.go([device(), device(host="B", site="Lab"), device(host="B", site="Lab"), user()])
        self.assertEqual(o["actions"][0], {"entity": "DEVICE", "action": "agent.offline_task", "rows": 3})
        self.assertEqual(o["sites"], [{"site": "Lab", "rows": 2}, {"site": "Azure", "rows": 1}])
        self.assertEqual(o["coverage"]["rows_by_entity"], {"DEVICE": 3, "USER": 1})
        self.assertEqual(o["coverage"]["summaries_cut"], 4)

    def test_remote_session_counted_once(self):
        # live 10 Dec: one session = USER web.remote.rto + DEVICE remote.jrto (with actor), same second
        rto = user("rto", "web.remote", date=1796857263)
        jrto = dict(device(cat="remote", action="jrto", date=1796857263), actor="tech@example.com")
        rows = [rto, jrto, user("rto", "web.remote", date=1796859000)]
        o = self.go(rows)
        self.assertEqual(o["flagged"], [])  # sessions are not on the default review list
        rs = o["remote_sessions"]
        self.assertEqual(rs["sessions"], 2)
        self.assertEqual(rs["by_user"], [{"actor": "tech@example.com", "sessions": 2, "devices": 2}])
        self.assertEqual({d["hostname"] for d in rs["by_device"]}, {"CAIT-AZ-SQL", "unknown"})
        self.assertEqual(o["coverage"]["remote_session_rows_merged"], 1)
        self.assertEqual(o["actors"][0]["actions"], {"web.remote.rto": 2})
        o = self.go(rows, flag_terms=["remote"])
        self.assertEqual([(x["entity"], x["hostname"]) for x in o["flagged"]], [("USER", None), ("DEVICE", "CAIT-AZ-SQL")])

    def test_policy_edit_flagged_patch_rows_not(self):
        edit = user("edit.and.push.changes", "policy", extra='"data.policy_name":"Server Patching",')
        o = self.go([edit, device(cat="policy", action="patch.start")])
        self.assertEqual([x["action"] for x in o["flagged"]], ["policy.edit.and.push.changes"])
        self.assertEqual(o["flagged"][0]["detail"]["data.policy_name"], "Server Patching")

    def test_user_row_without_actor_and_bad_summary(self):
        r = user(actor=None)
        r["summary"] = None
        o = self.go([r])
        self.assertEqual(o["coverage"]["user_rows_without_actor"], 1)
        self.assertEqual(o["actors"], [])


if __name__ == "__main__":
    unittest.main()
