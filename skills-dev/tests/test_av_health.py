"""Unit tests for drmm-edr-and-defender-health scripts/av_health.py. Run: python3 -m unittest discover -s tests"""
import unittest

from helpers import run

NOW = 1796601600000  # 7 Dec 2026 00:00 UTC
HOUR = 3600000


def dev(host, product="Datto AV", status="RunningAndUpToDate", os="Microsoft Windows Server 2022 Standard", online=True, **k):
    d = {"hostname": host, "operatingSystem": os, "online": online, "lastSeen": NOW - HOUR, "siteUid": "s1",
         "device_uid": "u-" + host, "device_type": "Main System Chassis", "antivirus": {"product": product, "status": status}}
    d.update(k)
    return d


WS = "Microsoft Windows 11 Pro"


def go(*devices, **extra):
    payload = {"params": {"now_ms": NOW}, "sites": {"s1": "Site One"}, "devices": list(devices)}
    payload.update(extra)
    return run("drmm-edr-and-defender-health", "av_health.py", payload)


class AvHealth(unittest.TestCase):
    def test_empty_scope_has_no_verdict(self):
        o = go()
        self.assertEqual(o["verdict"]["level"], "none")
        self.assertEqual(o["coverage"]["read"], 0)

    def test_tiers_servers_first_and_red(self):
        o = go(dev("W1", status="NotRunning", os=WS), dev("S2", status="RunningAndNotUpToDate"),
               dev("S1", status="NotRunning"), dev("W2", status="RunningAndNotUpToDate", os=WS), dev("OK"))
        self.assertEqual([(r["hostname"], r["tier"]) for r in o["ranked"]], [("S1", 1), ("S2", 2), ("W1", 3), ("W2", 4)])
        self.assertEqual(o["verdict"]["level"], "red")
        self.assertEqual(o["coverage"]["healthy"], 1)
        self.assertEqual(o["ranked"][0]["site"], "Site One")

    def test_out_of_date_only_is_orange(self):
        self.assertEqual(go(dev("S1", status="RunningAndNotUpToDate"))["verdict"]["level"], "orange")

    def test_server_from_os_name_not_device_type(self):
        o = go(dev("L1", status="NotRunning", os="Ubuntu 22.04", device_type="Server"))
        self.assertEqual(o["ranked"][0]["type"], "Workstation")

    def test_server_uids_override_os(self):
        o = go(dev("X", status="NotRunning", os=WS), server_uids=["u-X"])
        self.assertEqual(o["ranked"][0]["type"], "Server")

    def test_empty_antivirus_is_no_data(self):
        o = go(dev("N1", antivirus={}))
        self.assertEqual([r["hostname"] for r in o["no_data"]], ["N1"])
        self.assertEqual(o["coverage"]["healthy"], 0)

    def test_esxi_excluded(self):
        o = go(dev("E1", os="VMware ESXi 7.0.3", device_type="ESXi Host", antivirus={}, lastSeen=1714595887000))
        self.assertEqual(o["coverage"]["esxi_excluded"], 1)
        self.assertEqual(o["coverage"]["read"], 0)
        self.assertEqual(o["no_data"], [])

    def test_not_detected_is_coverage_gap_not_ranked(self):
        o = go(dev("U1", product=None, status="NotDetected"))
        self.assertEqual(o["ranked"], [])
        self.assertEqual(o["coverage_gaps"][0]["hostname"], "U1")

    def test_null_product_with_status(self):
        r = go(dev("L1", product=None, status="RunningAndNotUpToDate"))["ranked"][0]
        self.assertEqual((r["product"], r["family"], r["next"]), ("not reported", "Product not reported", "report_only"))

    def test_families_and_next(self):
        o = go(dev("D", product="Windows Defender Antivirus", status="NotRunning"),
               dev("C", product="CrowdStrike Falcon Sensor", status="NotRunning"),
               dev("A", product="Datto AV", status="NotRunning"))
        nxt = {r["hostname"]: (r["family"], r["next"]) for r in o["ranked"]}
        self.assertEqual(nxt["D"], ("Microsoft Defender", "run_request"))
        self.assertEqual(nxt["A"], ("Datto AV/EDR", "run_request"))
        self.assertEqual(nxt["C"], ("Other (report only)", "report_only"))

    def test_offline_only_unhealthy_verdict(self):
        o = go(dev("OK"), dev("S1", status="NotRunning", online=False, lastSeen=NOW - 400 * HOUR))
        self.assertEqual(o["ranked"], [])
        self.assertEqual(o["last_known"][0]["last_seen_ms"], NOW - 400 * HOUR)
        self.assertEqual(o["last_known"][0]["next"], "none_offline")
        self.assertEqual(o["verdict"]["level"], "orange")

    def test_nothing_online_is_unknown(self):
        o = go(dev("S1", status="NotRunning", online=False))
        self.assertEqual(o["verdict"]["level"], "unknown")

    def test_stale_check_in_labelled_not_offline(self):
        o = go(dev("S1", status="NotRunning", lastSeen=NOW - 72 * HOUR))
        r = o["ranked"][0]
        self.assertTrue(r["online"] and r["check_in_stale"])
        self.assertEqual(o["coverage"]["check_in_stale"], 1)

    def test_flat_fields_and_edr_membership(self):
        d = {"hostname": "F", "operatingSystem": WS, "online": True, "last_seen_ms": NOW, "device_uid": "u-F",
             "av_product": "Datto AV", "av_status": "NotRunning"}
        r = go(d, edr_uids=["u-F"], params={"now_ms": NOW, "matched": 5})
        self.assertTrue(r["ranked"][0]["edr_filter"])
        self.assertEqual(r["coverage"]["matched"], 5)


if __name__ == "__main__":
    unittest.main()
