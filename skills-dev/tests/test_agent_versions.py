"""Unit tests for drmm-agent-coverage-and-health scripts/agent_versions.py. Run: python3 -m unittest discover -s tests"""
import unittest

from helpers import run

NOW = 1796601600000  # 7 Dec 2026 00:00 UTC
DAY = 86400000
HOUR = 3600000
SITE = "site-1"
W22 = "Microsoft Windows Server 2022 Standard 10.0.20348"


def dev(**k):
    d = {"hostname": "H1", "operatingSystem": W22, "online": True, "lastSeen": NOW - HOUR, "device_uid": "uid-" + k.get("hostname", "H1"),
         "siteUid": SITE, "device_type": "Main System Chassis", "site": "S", "agent_version": "15.2.0.12507", "software_read": True}
    d.update(k)
    return d


def go(*devs, **params):
    return run("drmm-agent-coverage-and-health", "agent_versions.py", {"params": {"now_ms": NOW, **params}, "devices": list(devs)})


class AgentVersions(unittest.TestCase):
    def test_empty_scope_has_no_colour(self):
        o = go()
        self.assertIsNone(o["verdict"]["colour"])
        self.assertEqual(o["coverage"]["devices_read"], 0)

    def test_all_current_and_fresh_is_green(self):
        o = go(dev(), dev(hostname="W1", operatingSystem="Microsoft Windows 11 Pro"))
        self.assertEqual(o["verdict"]["colour"], "green")
        self.assertEqual(o["ranked"], [])

    def test_versions_behind_and_tiers(self):
        o = go(dev(hostname="NEW"), dev(hostname="MID", agent_version="4.4.11965.11965"),
               dev(hostname="OLD", agent_version="4.4.2249.2249"),
               dev(hostname="WS", operatingSystem="Microsoft Windows 10 Pro", agent_version="4.4.11965.11965"))
        self.assertEqual(o["coverage"]["newest_version_seen"], "15.2.0.12507")
        self.assertEqual([(r["hostname"], r["tier"]) for r in o["ranked"]], [("OLD", 1), ("MID", 2), ("WS", 4)])
        self.assertEqual(o["verdict"]["colour"], "red")
        self.assertEqual([v["version"] for v in o["versions"]], ["15.2.0.12507", "4.4.11965.11965", "4.4.2249.2249"])

    def test_class_from_os_name_not_device_type(self):
        o = go(dev(), dev(hostname="X", device_type="Desktop", agent_version="1.0"))
        self.assertEqual(o["ranked"][0]["class"], "server")
        o = go(dev(), dev(hostname="Y", operatingSystem="Microsoft Windows 11 Pro", device_type="Main System Chassis", agent_version="1.0"))
        self.assertEqual(o["ranked"][0]["class"], "workstation")

    def test_no_software_row_is_a_finding_but_not_read_is_not(self):
        o = go(dev(), dev(hostname="NOROW", agent_version=None), dev(hostname="UNREAD", agent_version=None, software_read=False))
        self.assertEqual([r["hostname"] for r in o["ranked"]], ["NOROW"])
        self.assertEqual(o["coverage"]["online_version_not_read"], 1)
        self.assertEqual(o["coverage"]["version_found"], 1)

    def test_unread_versions_block_green(self):
        o = go(dev(), dev(hostname="UNREAD", agent_version=None, software_read=False))
        self.assertEqual(o["verdict"]["colour"], "amber")

    def test_stale_check_in_is_labelled_not_offline_and_not_tier_1(self):
        o = go(dev(lastSeen=NOW - 6 * DAY))
        r = o["ranked"][0]
        self.assertTrue(r["check_in_stale"])
        self.assertEqual(r["tier"], 2)
        self.assertEqual(r["last_seen_ms"], NOW - 6 * DAY)
        self.assertEqual(o["coverage"]["offline"], 0)
        self.assertEqual(o["verdict"]["colour"], "amber")

    def test_stale_hours_parameter(self):
        self.assertEqual(go(dev(lastSeen=NOW - 30 * HOUR), stale_hours=48)["ranked"], [])

    def test_offline_split_and_last_seen_passed_through(self):
        o = go(dev(), dev(hostname="RECENT", online=False, lastSeen=NOW - 3 * DAY),
               dev(hostname="GONE", online=False, lastSeen=NOW - 100 * DAY))
        self.assertEqual([r["hostname"] for r in o["last_known"]], ["RECENT"])
        self.assertEqual([r["hostname"] for r in o["long_offline"]], ["GONE"])
        self.assertEqual(o["long_offline"][0]["last_seen_ms"], NOW - 100 * DAY)
        self.assertEqual(o["long_offline"][0]["last_seen_age_days"], 100.0)

    def test_nothing_online_has_explicit_verdict(self):
        o = go(dev(online=False, lastSeen=NOW - 2 * DAY), dev(hostname="B", online=False, lastSeen=NOW - 90 * DAY))
        self.assertIsNone(o["verdict"]["colour"])
        self.assertIn("No online device", o["verdict"]["headline"])

    def test_agentless_devices_set_apart(self):
        o = go(dev(), dev(hostname="SWITCH", operatingSystem=None, device_type="Datto Switch", agent_version=None),
               dev(hostname="esx1", device_uid=SITE + "-esx1", operatingSystem="VMware ESXi 7.0", lastSeen=NOW - 400 * DAY, agent_version=None))
        self.assertEqual(sorted(r["hostname"] for r in o["agentless"]), ["SWITCH", "esx1"])
        self.assertEqual(o["coverage"]["agent_devices"], 1)
        self.assertEqual(o["ranked"], [])

    def test_partial_coverage_blocks_green(self):
        self.assertEqual(go(dev(), devices_matched=40)["verdict"]["colour"], "amber")


if __name__ == "__main__":
    unittest.main()
