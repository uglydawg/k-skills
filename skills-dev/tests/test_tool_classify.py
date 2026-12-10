"""Tests for drmm-rogue-and-competing-tool-cleanup/scripts/tool_classify.py. Run: python3 -m unittest discover -s tests"""
import unittest

from helpers import run

NOW = 1796826600000  # 9 Dec 2026 14:30 UTC
HOUR = 3600000
SITE = "d2378d2f-9d3f-451d-a0b4-d069b6880b6c"
SRV_OS = "Microsoft Windows Server 2022 Standard 10.0.20348"
WS_OS = "Microsoft Windows 11 Pro 10.0.26300"


def dev(hostname="H1", software=(), **k):
    d = {"hostname": hostname, "device_uid": "uid-" + hostname, "siteUid": SITE, "site": "S",
         "operatingSystem": SRV_OS, "online": True, "lastSeen": NOW - HOUR, "device_type": "Main System Chassis",
         "software": None if software is None else [{"name": n, "version": "1.0"} for n in software]}
    d.update(k)
    return d


def comp(name, uid="c-uid"):
    return {"name": name, "component_uid": uid, "variables": []}


class ToolClassify(unittest.TestCase):
    def go(self, *devices, components=None, **params):
        payload = {"params": {"now_ms": NOW, **params}, "devices": list(devices)}
        if components is not None:
            payload["components"] = components
        return run("drmm-rogue-and-competing-tool-cleanup", "tool_classify.py", payload)

    def test_datto_and_kaseya_products_never_flagged(self):
        o = self.go(dev(software=["Datto RMM", "VSA X", "RocketAgent", "Datto EDR Agent", "Datto AV",
                                  "Unitrends Agent 10.8.5-1.6290_64 bit", "Datto Endpoint Backup", "CentraStage"]))
        self.assertEqual(o["ranked"], [])
        self.assertEqual(o["coverage"]["clean"], 1)
        self.assertEqual(o["verdict"]["colour"], "green")

    def test_unexpected_rmm_is_tier_1_red(self):
        o = self.go(dev(software=["LabTech Software Agent"]))
        self.assertEqual(o["ranked"][0]["tier"], 1)
        self.assertEqual(o["ranked"][0]["tools"][0]["label"], "unexpected")
        self.assertEqual(o["verdict"]["colour"], "red")

    def test_expected_gone_is_leftover(self):
        o = self.go(dev(software=["LabTech Software Agent"]), expected_gone=["ConnectWise Automate"])
        self.assertEqual(o["ranked"][0]["tier"], 2)
        self.assertEqual(o["ranked"][0]["tools"][0]["label"], "expected leftover")

    def test_server_from_os_not_device_type(self):
        o = self.go(dev("W1", ["AnyDesk"], operatingSystem=WS_OS, device_type="Main System Chassis"),
                    dev("S1", ["AnyDesk"], device_type="Notebook"))
        self.assertEqual([(r["hostname"], r["device_class"], r["tier"]) for r in o["ranked"]],
                         [("S1", "server", 3), ("W1", "workstation", 4)])

    def test_filter_flag_wins_over_os(self):
        o = self.go(dev(software=["AnyDesk"], operatingSystem=WS_OS, server=True))
        self.assertEqual(o["ranked"][0]["device_class"], "server")

    def test_vnc_alone_is_check_first_not_clean(self):
        o = self.go(dev(software=["UltraVNC"]))
        self.assertEqual(o["ranked"], [])
        self.assertEqual(o["check_first"][0]["tools"][0]["label"], "check first")
        self.assertEqual(o["coverage"]["clean"], 0)
        self.assertEqual((o["verdict"]["colour"], o["verdict"]["kind"]), ("orange", "check_first"))

    def test_unread_and_partial_are_not_clean(self):
        o = self.go(dev("A", software=None), dev("B", software_complete=False))
        c = o["coverage"]
        self.assertEqual((c["software_not_read"], c["software_partial"], c["clean"]), (1, 1, 0))

    def test_offline_goes_to_last_known_and_no_online_verdict(self):
        o = self.go(dev(software=["TeamViewer"], online=False))
        self.assertEqual([r["hostname"] for r in o["last_known"]], ["H1"])
        self.assertEqual(o["ranked"], [])
        self.assertEqual((o["verdict"]["colour"], o["verdict"]["kind"]), (None, "no_online_devices"))

    def test_stale_checkin_passed_through(self):
        o = self.go(dev(software=["TeamViewer"], lastSeen=NOW - 30 * HOUR))
        r = o["ranked"][0]
        self.assertTrue(r["checkin_stale"])
        self.assertTrue(r["online"])
        self.assertEqual((r["last_seen_ms"], r["device_uid"]), (NOW - 30 * HOUR, "uid-H1"))
        self.assertEqual(o["coverage"]["checkin_stale_online"], 1)

    def test_non_endpoints_set_apart(self):
        o = self.go(dev("CAITDBMA1", software=None, operatingSystem=None, device_type="Datto Continuity"),
                    dev("ESX1", software=None, device_uid=SITE + "-ESX1", operatingSystem="VMware ESXi 8.0"),
                    dev("H1"), devices_in_scope=3)
        c = o["coverage"]
        self.assertEqual((c["not_endpoints"], c["software_read"], c["software_not_read"], c["devices_in_scope"]), (2, 1, 0, 3))

    def test_uninstaller_mapping_skips_installer_and_datto_toggle(self):
        comps = [comp("ConnectWise ScreenConnect (Control) [WIN]", "installer"),
                 comp("ScreenConnect (ConnectWise Control) Uninstaller [WIN]", "35dc88ce-ddc2-4640-be09-1a3ab65c2e1b"),
                 comp("ConnectWise Automate (LabTech) Agent Uninstaller [WIN]", "6c59cec6-565d-4987-ac3d-a7fde339fd29"),
                 comp("Toggle Datto RMM Agent Uninstall Capability [WIN]", "toggle"),
                 comp("Uninstall MSI Software [WIN]", "msi")]
        o = self.go(dev(software=["ScreenConnect Client (abc123)", "LabTech Software Agent", "AnyDesk"]), components=comps)
        u = {t["tool"]: [c["component_uid"] for c in t["uninstaller"]] for t in o["ranked"][0]["tools"]}
        self.assertEqual(u["ConnectWise Control (ScreenConnect)"], ["35dc88ce-ddc2-4640-be09-1a3ab65c2e1b"])
        self.assertEqual(u["ConnectWise Automate (LabTech)"], ["6c59cec6-565d-4987-ac3d-a7fde339fd29"])
        self.assertEqual(u["AnyDesk"], [])
        self.assertEqual([c["component_uid"] for c in o["generic_uninstallers"]], ["msi"])

    def test_no_components_given_is_null_not_empty(self):
        o = self.go(dev(software=["AnyDesk"]))
        self.assertIsNone(o["ranked"][0]["tools"][0]["uninstaller"])

    def test_extra_watch(self):
        o = self.go(dev(software=["Private Internet Access"]), extra_watch=["Private Internet Access"])
        self.assertEqual(o["ranked"][0]["tools"][0]["category"], "customer_list")


if __name__ == "__main__":
    unittest.main()
