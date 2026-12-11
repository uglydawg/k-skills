"""Unit tests for drmm-backup-coverage-and-failure-review/scripts/backup_coverage.py. Run: python3 -m unittest discover -s tests"""
import unittest

from helpers import run

SRV, WS = "Microsoft Windows Server 2022 Standard", "Microsoft Windows 10 Pro"


def dev(host, os_name=SRV, software=(), complete=True, online=True):
    return {"hostname": host, "device_uid": "u-" + host, "operatingSystem": os_name, "online": online, "lastSeen": 1788000000000,
            "software": None if software is None else [{"name": n, "version": "1"} for n in software], "software_complete": complete}


def go(devices=(), alerts=(), **params):
    return run("drmm-backup-coverage-and-failure-review", "backup_coverage.py", {"devices": list(devices), "alerts": list(alerts), "params": params})


class BackupCoverage(unittest.TestCase):
    def test_classes(self):
        out = go([dev("ws", WS), dev("srv"), dev("ok", software=["Datto Windows Agent"]), dev("cut", software=["bash"], complete=False),
                  dev("unread", software=None), dev("SIRIS", None)])
        self.assertEqual([r["hostname"] for r in out["uncovered"]], ["srv", "ws"])
        self.assertEqual([r["hostname"] for r in out["not_confirmed"]], ["cut"])
        self.assertEqual([r["hostname"] for r in out["software_not_read"]], ["unread"])
        self.assertEqual([r["hostname"] for r in out["not_endpoints"]], ["SIRIS"])
        self.assertIn("2 device(s) with no backup agent found, 1 of them servers", out["verdict"]["text"])

    def test_two_products_and_workplace_not_backup(self):
        out = go([dev("sql", software=["Datto Windows Agent", "Unitrends Agent 10.6"]), dev("wp", software=["Datto Workplace"])])
        self.assertEqual(out["two_products"][0]["products"], ["Datto SIRIS/ALTO agent", "Unitrends"])
        self.assertEqual([r["hostname"] for r in out["uncovered"]], ["wp"])

    def test_cloud_continuity_counts(self):
        self.assertEqual(go([dev("az", software=["Datto Cloud Continuity"])])["by_product"], {"Datto Cloud Continuity": 1})

    def test_custom_agents_and_ignore(self):
        out = go([dev("a", software=["MyBackup 2"]), dev("b", software=["Veeam Agent for Microsoft Windows"])],
                 agents={"mybackup": "MyBackup"}, ignore=["veeam"])
        self.assertEqual(out["by_product"], {"MyBackup": 1})
        self.assertEqual([r["hostname"] for r in out["uncovered"]], ["b"])

    def test_alerts_backup_only_open_first(self):
        a = lambda uid, mon, res=False, ts=1, dev_uid="u-ok": {"alertUid": uid, "monitor_type": mon, "resolved": res, "timestamp": ts,
                                                               "source": {"device_uid": dev_uid}}
        out = go([dev("ok", software=["Datto Backup Agent"])],
                 [a("r", "backup_management_ctx", True, 1), a("o", "backup_management_ctx", ts=2), a("o", "backup_management_ctx", ts=2),
                  a("x", "patch_ctx"), a("other", "backup_management_ctx", dev_uid="u-elsewhere")])
        self.assertEqual([r["alert_uid"] for r in out["alerts"]], ["o", "r"])
        self.assertEqual(out["verdict"]["code"], "flagged")
        self.assertEqual(go([dev("ok", software=["Datto Backup Agent"])])["verdict"]["code"], "clear")
        self.assertEqual(go()["verdict"]["code"], "nothing_read")


if __name__ == "__main__":
    unittest.main()
