"""Unit tests for drmm-shadow-ai-inventory scripts/ai_match.py. Run: python3 -m unittest discover -s tests"""
import unittest

from helpers import run

NOW = 1796826954000  # 9 Dec 2026 14:35 UTC
HOUR = 3600000


def dev(hostname="H1", software=(), **k):
    d = {"hostname": hostname, "site": "S", "device_uid": "u-" + hostname, "operating_system": "Microsoft Windows 11 Pro 10.0.26300",
         "online": True, "last_seen_ms": NOW - HOUR, "server": None, "device_type": "Notebook",
         "software": None if software is None else [{"name": n, "version": v} for n, v in software], "software_complete": True}
    d.update(k)
    return d


def go(*devices):
    return run("drmm-shadow-ai-inventory", "ai_match.py", {"params": {"now_ms": NOW}, "devices": list(devices)})


class AiMatch(unittest.TestCase):
    def test_empty(self):
        o = go()
        self.assertEqual(o["coverage"]["devices"], 0)
        self.assertEqual(o["devices"], [])

    def test_match_case_insensitive_and_counts(self):
        o = go(dev("A", [("ChatGPT", "1.2025.1"), ("Ollama version 0.3.12", "0.3.12")]), dev("B", [("chatgpt", "1.2025.2")]),
               dev("C", [("Notepad++", "8")]))
        self.assertEqual(o["coverage"]["devices_with_ai_tools"], 2)
        self.assertEqual(o["coverage"]["clean"], 1)
        tools = {t["tool"]: t for t in o["by_tool"]}
        self.assertEqual(tools["ChatGPT desktop"]["devices"], 2)
        self.assertEqual(tools["ChatGPT desktop"]["versions"], {"1.2025.1": 1, "1.2025.2": 1})
        self.assertEqual(o["by_site"], [{"site": "S", "devices": 2}])

    def test_bare_copilot_is_builtin_not_a_finding(self):
        o = go(dev("A", [("Copilot", "158.0.4370.61"), ("Microsoft Edge", "158.0.4370.61")]))
        self.assertEqual(o["coverage"]["devices_with_ai_tools"], 0)
        self.assertEqual(o["coverage"]["clean"], 1)
        self.assertEqual(o["builtin"][0]["devices"], 1)

    def test_github_copilot_is_a_finding_not_builtin(self):
        o = go(dev("A", [("GitHub Copilot", "1.0")]))
        self.assertEqual([t["tool"] for t in o["by_tool"]], ["GitHub Copilot"])
        self.assertEqual(o["builtin"], [])

    def test_claude_exact_name_only(self):
        o = go(dev("A", [("Claude", "1.0")]), dev("B", [("Claude Monet Screensaver", "1")]))
        self.assertEqual([r["hostname"] for r in o["devices"]], ["A"])

    def test_shortest_matching_name_gives_version(self):
        o = go(dev("A", [("Krisp Audio Drivers", "3.0.4.1"), ("Krisp", "2.39.8")]))
        self.assertEqual(o["devices"][0]["tools"][0]["version"], "2.39.8")
        self.assertEqual(o["by_tool"][0]["devices"], 1)

    def test_not_read_is_not_clean(self):
        o = go(dev("A", software=None), dev("B", [("x", "1")]))
        c = o["coverage"]
        self.assertEqual((c["software_not_read"], c["software_read"], c["clean"]), (1, 1, 1))

    def test_partial_list_without_match_is_not_clean(self):
        o = go(dev("A", [("x", "1")], software_complete=False))
        self.assertEqual((o["coverage"]["clean"], o["coverage"]["partial_no_match"], o["coverage"]["software_partial"]), (0, 1, 1))

    def test_empty_list_counted(self):
        self.assertEqual(go(dev("A", []))["coverage"]["software_empty"], 1)

    def test_server_from_os_name_not_device_type(self):
        o = go(dev("SRV", [("Ollama", "0.3")], operating_system="Microsoft Windows Server 2022 Standard", device_type="Main System Chassis"),
               dev("WS", [("Ollama", "0.3")], device_type="Server"))
        self.assertEqual([r["hostname"] for r in o["review"]], ["SRV"])
        self.assertEqual(o["devices"][0]["hostname"], "SRV")
        self.assertEqual({r["hostname"]: r["role"] for r in o["devices"]}, {"SRV": "server", "WS": "workstation"})

    def test_server_from_filter_membership(self):
        o = go(dev("LNX", [("ollama", "0.3")], operating_system="Ubuntu 22.04", server=True),
               dev("LNX2", [("ollama", "0.3")], operating_system="Ubuntu 22.04"))
        self.assertEqual({r["hostname"]: r["role"] for r in o["devices"]}, {"LNX": "server", "LNX2": "unknown"})
        self.assertEqual(o["coverage"]["unknown_role_with_ai_tools"], 1)

    def test_esxi_excluded(self):
        o = go(dev("ESX", [("Ollama", "1")], operating_system="VMware ESXi 7.0"), dev("H", [("Ollama", "1")], esxi=True))
        self.assertEqual((o["coverage"]["esxi_excluded"], o["coverage"]["devices"]), (2, 0))

    def test_last_seen_passthrough_and_stale_label(self):
        o = go(dev("FRESH", [("Ollama", "1")]), dev("STALE", [("Ollama", "1")], last_seen_ms=NOW - 50 * HOUR),
               dev("OFF", [("Ollama", "1")], online=False, last_seen_ms=NOW - 50 * HOUR))
        rows = {r["hostname"]: r for r in o["devices"]}
        self.assertEqual(rows["STALE"]["last_seen_ms"], NOW - 50 * HOUR)
        self.assertEqual(rows["STALE"]["last_seen_age_hours"], 50.0)
        self.assertTrue(rows["STALE"]["check_in_stale"])
        self.assertEqual(rows["STALE"]["state"], "online")
        self.assertFalse(rows["FRESH"]["check_in_stale"])
        self.assertFalse(rows["OFF"]["check_in_stale"])
        self.assertEqual(rows["OFF"]["state"], "offline (last reported)")

    def test_only_offline_hits_counted_apart(self):
        o = go(dev("OFF", [("ChatGPT", "1")], online=False), dev("ON", [("x", "1")]))
        c = o["coverage"]
        self.assertEqual((c["devices_with_ai_tools_online"], c["devices_with_ai_tools_offline"]), (0, 1))


if __name__ == "__main__":
    unittest.main()
