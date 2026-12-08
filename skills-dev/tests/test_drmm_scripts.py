"""Unit tests for the bundled Datto RMM scripts. Run: python3 -m unittest discover -s tests"""
import unittest

from helpers import run

NOW = 1796601600000  # 7 Dec 2026 00:00 UTC
DAY = 86400000
GB = 10 ** 9


class DiskRank(unittest.TestCase):
    skill, script = "drmm-disk-space-rescue-and-forecast", "disk_rank.py"

    def go(self, *vols, **params):
        return run(self.skill, self.script, {"params": {"now_ms": NOW, **params}, "volumes": list(vols)})

    @staticmethod
    def vol(**k):
        v = {"hostname": "H1", "site": "S", "device_type": "server", "online": True, "volume": "C:", "size": 100 * GB,
             "free": 50 * GB, "alert_times_ms": [], "open_since_ms": None, "days_to_full": None}
        v.update(k)
        return v

    def test_empty(self):
        self.assertEqual(self.go()["coverage"]["volumes"], 0)

    def test_tiers(self):
        o = self.go(self.vol(free=3 * GB), self.vol(hostname="H2", free=8 * GB), self.vol(hostname="H3"))
        self.assertEqual([r["tier"] for r in o["ranked"]], [1, 2])
        self.assertEqual(o["coverage"]["healthy_volumes"], 1)

    def test_missing_size_or_free_is_no_data_not_healthy(self):
        o = self.go(self.vol(size=None, free=None), self.vol(hostname="H2", size=0, free=0), self.vol(hostname="H3", free=None))
        self.assertEqual(o["coverage"]["volumes_without_size"], 3)
        self.assertEqual(o["coverage"]["healthy_volumes"], 0)
        self.assertEqual(o["ranked"], [])

    def test_zero_free_is_critical(self):
        self.assertEqual(self.go(self.vol(free=0))["ranked"][0]["tier"], 1)

    def test_offline_goes_to_last_known(self):
        o = self.go(self.vol(online=False, free=2 * GB), self.vol(hostname="H2", free=2 * GB))
        self.assertEqual([r["hostname"] for r in o["last_known"]], ["H1"])
        self.assertEqual([r["hostname"] for r in o["ranked"]], ["H2"])

    def test_servers_before_workstations(self):
        o = self.go(self.vol(hostname="W1", device_type="workstation", free=2 * GB), self.vol(hostname="S1", free=2 * GB))
        self.assertEqual([r["hostname"] for r in o["ranked"]], ["S1", "W1"])

    def test_projected_full_raises_tier(self):
        self.assertEqual(self.go(self.vol(free=9 * GB, days_to_full=10))["ranked"][0]["tier"], 1)

    def test_no_days_to_full_is_not_zero(self):
        self.assertEqual(self.go(self.vol(days_to_full=None))["coverage"]["healthy_volumes"], 1)

    def test_alerts_on_three_days_raise_tier(self):
        o = self.go(self.vol(free=9 * GB, alert_times_ms=[NOW - DAY, NOW - 2 * DAY, NOW - 3 * DAY]))
        self.assertEqual(o["ranked"][0]["tier"], 1)

    def test_three_alerts_same_day_stay_tier_2(self):
        o = self.go(self.vol(free=9 * GB, alert_times_ms=[NOW - 1000, NOW - 2000, NOW - 3000]))
        self.assertEqual(o["ranked"][0]["tier"], 2)

    def test_devices_counted_by_hostname(self):
        o = self.go(self.vol(free=9 * GB), self.vol(volume="D:", free=1 * GB))
        self.assertEqual((o["coverage"]["devices"], o["coverage"]["volumes"]), (1, 2))

    def test_disk_warn_override(self):
        self.assertEqual(self.go(self.vol(free=15 * GB), disk_warn=20)["ranked"][0]["tier"], 2)


class PatchCause(unittest.TestCase):
    skill, script = "drmm-patch-failure-recovery", "patch_cause.py"
    DEV = {"hostname": "H1", "online": True, "reboot_required": False, "patch_status": "InstallError",
           "device_type": "server", "system_free_pct": 50}

    def diag(self, patches=(), alerts=(), done=(), **dev):
        return run(self.skill, self.script, {"device": {**self.DEV, **dev}, "patches": list(patches),
                                             "alerts": list(alerts), "steps_done": list(done)})

    FAILED = [{"kb": "KB1", "title": "t", "install_status": "FAILED"}]

    def test_list_mode(self):
        o = run(self.skill, self.script, {"mode": "list", "devices": [
            {"hostname": "A", "online": True, "patch_status": "InstallError", "device_type": "workstation"},
            {"hostname": "B", "online": True, "patch_status": "InstallError", "device_type": "server"},
            {"hostname": "C", "online": False, "patch_status": "InstallError"},
            {"hostname": "D", "online": True, "patch_status": "NoPolicy"}]})
        self.assertEqual([r["hostname"] for r in o["ranked"]], ["B", "A"])
        self.assertEqual(len(o["last_known"]), 1)
        self.assertEqual(o["coverage"]["devices"], 4)

    def test_list_mode_empty(self):
        self.assertEqual(run(self.skill, self.script, {"mode": "list", "devices": []})["coverage"]["devices"], 0)

    def test_restart_first(self):
        self.assertEqual(self.diag(self.FAILED, reboot_required=True)["primary_cause"], "restart_pending")

    def test_disk_code(self):
        self.assertEqual(self.diag(alerts=[{"result_code": "0x80070070"}])["primary_cause"], "disk_full")

    def test_code_case_prefix_and_spaces(self):
        for code in ("0x800F081F", "0X800F081F", " 0x800f081f "):
            with self.subTest(code=code):
                self.assertEqual(self.diag(alerts=[{"result_code": code}])["primary_cause"], "component_store")

    def test_unknown_code_is_unexplained(self):
        o = self.diag(alerts=[{"result_code": "0xDEADBEEF"}])
        self.assertEqual(o["primary_cause"], "unknown")
        self.assertEqual(o["coverage"]["unexplained_codes"], ["0xdeadbeef"])

    def test_failed_patch_without_code(self):
        self.assertEqual(self.diag(self.FAILED)["primary_cause"], "windows_update_state")

    def test_nothing_failed_no_steps(self):
        o = self.diag()
        self.assertIsNone(o["primary_cause"])
        self.assertEqual(o["steps"], [])

    def test_done_steps_are_skipped(self):
        o = self.diag(self.FAILED, done=["restart_pending"], reboot_required=True)
        self.assertEqual(o["primary_cause"], "windows_update_state")
        self.assertEqual(self.diag(self.FAILED, done=["windows_update_state"])["steps"], [])

    def test_low_system_free_alone(self):
        self.assertEqual(self.diag(system_free_pct=4.2)["primary_cause"], "disk_full")

    def test_unknown_system_free_adds_no_disk_evidence(self):
        o = self.diag(alerts=[{"result_code": "0x80070070"}], system_free_pct=None)
        self.assertTrue(all("free" not in " ".join(s["evidence"]) for s in o["steps"]))

    def test_servicing_corruption_flags_cycle(self):
        self.assertTrue(self.diag(servicing_corruption=True)["cycle_at_risk"])


class RebootRank(unittest.TestCase):
    skill, script = "drmm-reboot-debt-finder", "reboot_rank.py"

    def go(self, *devs, **params):
        return run(self.skill, self.script, {"params": {"now_ms": NOW, **params}, "devices": list(devs)})

    @staticmethod
    def dev(**k):
        d = {"hostname": "H1", "site": "S", "device_type": "server", "online": True, "reboot_required": True,
             "patch_status": "InstallError", "over_30_days": False, "logged_on_user": None, "patch_alert_times_ms": []}
        d.update(k)
        return d

    def test_empty(self):
        self.assertEqual(self.go()["coverage"]["devices"], 0)

    def test_tiers(self):
        o = self.go(self.dev(), self.dev(hostname="W1", device_type="workstation", patch_status="Fully patched"),
                    self.dev(hostname="W2", device_type="workstation", over_30_days=True), self.dev(hostname="S2", patch_status=None))
        self.assertEqual({r["hostname"]: r["tier"] for r in o["ranked"]}, {"H1": 1, "S2": 2, "W2": 3, "W1": 4})

    def test_clear_and_offline(self):
        o = self.go(self.dev(reboot_required=False), self.dev(hostname="H2", online=False))
        self.assertEqual(o["coverage"]["no_restart_pending"], 1)
        self.assertEqual(len(o["last_known"]), 1)

    def test_missing_reboot_required_is_unknown_not_clear(self):
        d = self.dev()
        del d["reboot_required"]
        c = self.go(d)["coverage"]
        self.assertEqual((c["no_restart_pending"], c["restart_unknown"]), (0, 1))

    def test_logged_on_user(self):
        o = self.go(self.dev(device_type="workstation", logged_on_user="jo"))
        self.assertTrue(o["ranked"][0]["can_restart"].startswith("User logged on"))

    def test_window_states(self):
        ws = self.dev(device_type="workstation")
        cases = [({}, "Window not known"),
                 ({"window_set": True, "window_open_now": False}, "Outside your window"),
                 ({"window_set": True, "window_open_now": None}, "Window not known"),
                 ({"window_set": True, "window_open_now": True}, "Can restart now")]
        for params, want in cases:
            with self.subTest(params=params):
                self.assertEqual(self.go(ws, **params)["ranked"][0]["can_restart"], want)

    def test_server_always_needs_confirmation(self):
        self.assertEqual(self.go(self.dev(), window_set=True, window_open_now=True)["ranked"][0]["can_restart"], "Confirm window in chat")
        self.assertEqual(self.go(self.dev())["ranked"][0]["can_restart"], "Needs your window")

    def test_oldest_patch_alert_age(self):
        o = self.go(self.dev(patch_alert_times_ms=[NOW - 5 * DAY, NOW - 2 * DAY]))
        self.assertEqual(o["ranked"][0]["oldest_patch_alert_days"], 5.0)


if __name__ == "__main__":
    unittest.main()
