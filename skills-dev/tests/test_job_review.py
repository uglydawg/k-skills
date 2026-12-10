"""Unit tests for drmm-job-and-automation-run-review/scripts/job_review.py. Run: python3 -m unittest discover -s tests"""
import unittest

from helpers import run

NOW = 1796774400000  # 9 Dec 2026 00:00 UTC (ms)
U1 = "0ae3d515-6f12-3a0d-1a26-dd77e6a892de"
WINDOW = {"from": "2026-12-08T00:00:00Z", "to": "2026-12-09T23:59:59Z"}


def summary(uid, host, cat, action, tail):
    return ('{"device.hostname":"%s","device.uid":"%s","entity":"device","event.action":"%s",'
            '"event.category":"%s",%s…' % (host, uid, action, cat, tail))


def job_row(uid=U1, host="CAIT-AZ-SQL", site="Azure", date=1796763898.96, has_output=True):
    return {"id": "r-%s-%s" % (host, date), "entity": "DEVICE", "category": "job", "action": "deployment", "date": date,
            "hostname": host, "site": site, "has_output": has_output,
            "summary": summary(uid, host, "job", "deployment", '"job.deployment_id":1293009376,"job.id":129300')}


def agent_row(uid=U1, host="CAIT-AZ-SQL", date=1796701662.536):
    return {"id": "a-%s" % date, "entity": "DEVICE", "category": "agent", "action": "offline_task", "date": date,
            "hostname": host, "site": "Azure", "has_output": True,
            "summary": summary(uid, host, "agent", "offline_task", '"managed_software.id":153,"managed_softwar')}


def user_row(date=1796699554.117):
    return {"id": "u-%s" % date, "entity": "USER", "category": "account", "action": "login", "date": date,
            "hostname": None, "actor": "someone@example.com",
            "summary": '{"data.source":"WEB","entity":"user","source.forwarded_ip":"34.231.104.171","user.email":"someone@exa…',
            "has_output": False}


def status(job_uid="77de78b9-103f-4c08-8fa1-e4ed8af384a3", dev=U1, created=1796763899000, job_status="completed",
           deploy="Failure", comp="Get Largest Files and Folders on Disk (DattoSize) [WIN]", comp_status="Failure",
           err="Object reference not set to an instance of an object."):
    return {"job_uid": job_uid, "job": {"uid": job_uid, "status": job_status, "dateCreated": created},
            "results": {"deviceUid": dev, "ranOn": created, "jobDeploymentStatus": deploy,
                        "components": [{"name": comp, "status": comp_status, "has_stdout": False, "has_stderr": bool(err)}]},
            "stderr": [{"component": comp, "output": err}] if err else []}


def dev(uid=U1, host="CAIT-AZ-SQL", online=True, last_seen=NOW - 3600000):
    return {"device_uid": uid, "hostname": host, "site": "Azure", "online": online, "last_seen_ms": last_seen}


class JobReview(unittest.TestCase):
    def go(self, activity=(), statuses=(), devices=(), complete=True, **params):
        return run("drmm-job-and-automation-run-review", "job_review.py",
                   {"params": {"now_ms": NOW, **params}, "scope": "test", "window": WINDOW,
                    "pages": {"read": 1, "complete": complete}, "activity": list(activity),
                    "job_status": list(statuses), "devices": list(devices)})

    def test_empty_window(self):
        o = self.go()
        self.assertEqual(o["verdict"]["code"], "no_job_rows")
        self.assertEqual(o["coverage"]["rows_read"], 0)

    def test_seconds_date_and_truncated_summary(self):
        o = self.go([job_row(), agent_row()])
        c = o["coverage"]
        self.assertEqual(c["window_read"]["newest_row"], "2026-12-08T21:04:58Z")
        self.assertEqual(c["summaries_cut"], 2)
        self.assertEqual(c["job_rows"], 1)
        self.assertEqual(o["job_runs"]["by_device"][0]["device_uid"], U1)
        self.assertEqual(o["activity_counts"][0]["rows"], 1)

    def test_job_rows_without_status_have_no_outcome(self):
        o = self.go([job_row(), job_row(date=1796800000.0)])
        self.assertEqual(o["verdict"]["code"], "outcomes_unknown")
        self.assertEqual(o["components"], [])
        self.assertEqual(o["coverage"]["job_rows_with_outcome"], 0)
        self.assertEqual(o["job_runs"]["has_output_true"], 2)

    def test_known_live_job_is_failure_and_matched(self):
        o = self.go([job_row()], [status()], [dev()])
        out = o["outcomes"][0]
        self.assertEqual(out["outcome"], "failed")
        self.assertTrue(out["in_activity_log"])
        self.assertEqual(out["first_error_line"], "Object reference not set to an instance of an object.")
        self.assertEqual(o["components"][0]["component"], "Get Largest Files and Folders on Disk (DattoSize) [WIN]")
        self.assertEqual(o["coverage"]["job_rows_with_outcome"], 1)
        self.assertEqual(o["verdict"]["code"], "failures")

    def test_status_without_row_is_reported(self):
        o = self.go([], [status(created=1796000000000)])
        self.assertEqual(o["coverage"]["outcomes_not_in_activity_log"], 1)

    def test_success_unfinished_and_unknown(self):
        o = self.go([], [status(job_uid="a", deploy="Success", comp_status="Success", err=None),
                         status(job_uid="b", job_status="running", deploy=None, comp_status=None, err=None),
                         status(job_uid="c", job_status="completed", deploy="Warning", comp_status="Warning", err=None)])
        self.assertEqual([x["outcome"] for x in o["outcomes"]], ["succeeded", "not finished", "unclassified"])
        self.assertEqual(o["coverage"]["statuses_not_classified"], {"Warning": 1})
        self.assertEqual(o["verdict"]["code"], "no_failures")

    def test_looks_like_component(self):
        uids = ["d1", "d2", "d3"]
        o = self.go([], [status(job_uid=u, dev=u, err="Access is denied.") for u in uids],
                    [dev(uid=u, host=u.upper()) for u in uids])
        self.assertEqual(o["components"][0]["verdict"], "Looks like the Component")

    def test_mostly_offline(self):
        o = self.go([], [status(dev="d1"), status(job_uid="x", dev="d2")],
                    [dev(uid="d1", host="D1", online=False), dev(uid="d2", host="D2", online=False)])
        self.assertEqual(o["components"][0]["verdict"], "Mostly offline devices")
        self.assertEqual(len(o["offline_failures"]), 2)

    def test_repeat_failures(self):
        o = self.go([], [status(job_uid="a"), status(job_uid="b", created=1796800000000)], [dev()])
        self.assertEqual(o["repeat_failures"], [{"hostname": "CAIT-AZ-SQL", "component": "Get Largest Files and Folders on Disk (DattoSize) [WIN]", "failures": 2}])

    def test_stale_checkin_online_not_offline(self):
        ls = NOW - 6 * 86400000
        o = self.go([], [status()], [dev(last_seen=ls)])
        self.assertEqual(o["offline_failures"], [])
        s = o["stale_checkin_failures"][0]
        self.assertEqual(s["last_seen_ms"], ls)
        self.assertEqual(s["last_seen_hours"], 144.0)

    def test_user_rows_counted_not_shown(self):
        o = self.go([user_row(), job_row()])
        self.assertEqual(o["coverage"]["rows_by_entity"], {"USER": 1, "DEVICE": 1})
        self.assertNotIn("34.231.104.171", str(o))
        self.assertNotIn("example.com", str(o))

    def test_error_line_redacted(self):
        o = self.go([], [status(err="Cannot reach 10.0.0.5 (aa:bb:cc:dd:ee:ff) password=hunter2\nsecond line")])
        e = o["outcomes"][0]["first_error_line"]
        self.assertEqual(e, "Cannot reach [IP] ([MAC]) password=[redacted]")

    def test_partial_read_window(self):
        o = self.go([agent_row(date=1796700000.0), agent_row(date=1796731200.0)], complete=False)
        w = o["coverage"]["window_read"]
        self.assertEqual(w["to"], "2026-12-08T12:00:00Z")
        self.assertEqual(w["hours"], 12.0)
        self.assertEqual(o["coverage"]["window_requested"]["hours"], 48.0)

    def test_batch_same_second(self):
        rows = [job_row(uid="u%d" % i, host="H%d" % i, date=1796729640.299) for i in range(3)]
        o = self.go(rows)
        self.assertEqual(o["job_runs"]["batches"], [{"time": "2026-12-08T11:34:00Z", "devices": 3}])

    def test_bad_summary_tolerated(self):
        r = job_row()
        r["summary"] = None
        r2 = job_row(date=1796800000.0)
        r2["summary"] = '{"device.hostname":"CAI…'
        o = self.go([r, r2])
        self.assertEqual(o["coverage"]["job_rows"], 2)


if __name__ == "__main__":
    unittest.main()
