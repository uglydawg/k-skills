"""Unit tests for drmm-windows-10-exit-planner scripts/win10_exit.py. Run: python3 -m unittest discover -s tests"""
import unittest

from helpers import run

NOW = 1796601600000  # 7 Dec 2026 00:00 UTC
HOUR = 3600000
GIB = 1024 ** 3


def audit(cpu="Intel(R) Core(TM) i5-8250U CPU @ 1.60GHz", ram=8 * GIB, cores=4, c_size=256 * GIB, maker="LENOVO", model="20L5"):
    return {"processors": [{"name": cpu}],
            "physicalMemory": [{"module": "DIMM0", "size": ram}, {"module": "RAM A", "size": None}],
            "logicalDisks": [{"diskIdentifier": "C:", "freespace": 10 * GIB, "size": c_size},
                             {"diskIdentifier": "D:", "freespace": None, "size": None}],
            "systemInfo": {"manufacturer": maker, "model": model, "totalPhysicalMemory": ram, "totalCpuCores": cores}}


def dev(hostname="W1", **k):
    d = {"device_uid": "u-" + hostname, "hostname": hostname, "site": "S", "online": True, "device_type": "Desktop",
         "operatingSystem": "Microsoft Windows 10 Pro 10.0.19045", "lastSeen": NOW - HOUR, "audit": audit()}
    d.update(k)
    return d


class Win10Exit(unittest.TestCase):
    skill, script = "drmm-windows-10-exit-planner", "win10_exit.py"

    def go(self, *devs, **top):
        return run(self.skill, self.script, dict({"params": {"now_ms": NOW}, "devices": list(devs)}, **top))

    def test_empty_scope_is_green_none_left(self):
        o = self.go()
        self.assertEqual(o["verdict"]["code"], "none_left")
        self.assertEqual(o["coverage"]["windows_10"], 0)

    def test_windows_11_and_server_are_not_windows_10(self):
        o = self.go(dev("A", operatingSystem="Microsoft Windows 11 Pro 10.0.22631"),
                    dev("B", operatingSystem="Microsoft Windows Server 2019 Standard 10.0.17763"), dev("C"))
        self.assertEqual(o["coverage"]["not_windows_10"], 2)
        self.assertEqual([r["hostname"] for r in o["ranked"]], ["C"])

    def test_minimums_block_from_audit(self):
        o = self.go(dev("M", audit=audit(ram=2 * GIB)), dev("K", audit=audit(cores=1)), dev("D", audit=audit(c_size=32 * GIB)))
        self.assertTrue(all(r["state"] == "blocked" for r in o["ranked"]))
        self.assertEqual({b["blocker"] for b in o["by_blocker"]},
                         {"Less than 4 GB memory", "Fewer than 2 cores", "System disk under 64 GB"})
        self.assertEqual(o["verdict"]["code"], "blocked_online")

    def test_4gb_vm_reporting_just_under_4gib_is_not_blocked(self):
        # live: a 4 GB VMware desktop reports totalPhysicalMemory 4293943296, a little under 4 GiB
        o = self.go(dev(audit=audit(ram=4293943296, cores=2)))
        self.assertEqual(o["ranked"][0]["state"], "not_known")

    def test_never_ready_without_readiness_result_even_with_new_cpu(self):
        r = self.go(dev(audit=audit(cpu="Intel(R) Core(TM) Ultra 7 155H")))["ranked"][0]
        self.assertEqual(r["state"], "not_known")
        self.assertEqual(r["cpu_hint"], "likely_supported")

    def test_readiness_result_from_user(self):
        o = self.go(dev("R", readiness="ready"), dev("B", readiness="blocked", readiness_reason="TPM 2.0 missing"))
        self.assertEqual([(r["hostname"], r["state"]) for r in o["ranked"]], [("R", "ready"), ("B", "blocked")])
        self.assertEqual(o["by_blocker"], [{"blocker": "TPM 2.0 missing", "devices": 1}])

    def test_cpu_hints_are_conservative(self):
        cases = {
            "Intel(R) Core(TM) i7-8850H CPU @ 2.60GHz": "likely_supported",
            "Intel(R) Core(TM) i7-1165G7 @ 2.80GHz": "likely_supported",
            "Intel(R) Core(TM) i5-10400 CPU @ 2.90GHz": "likely_supported",
            "Intel(R) Core(TM) i5-6400T CPU @ 2.20GHz": "likely_unsupported",
            "Intel(R) Core(TM) i7-7700 CPU @ 3.60GHz": "unknown",
            "Intel(R) Core(TM) i5 CPU 520M @ 2.40GHz": "unknown",
            "Intel(R) Core(TM)2 Duo CPU E8400 @ 3.00GHz": "likely_unsupported",
            "AMD Ryzen 5 3600 6-Core Processor": "likely_supported",
            "AMD Ryzen 7 PRO 4750U with Radeon Graphics": "likely_supported",
            "AMD Ryzen 5 2400G with Radeon Vega Graphics": "unknown",
            "AMD Ryzen 7 1700 Eight-Core Processor": "likely_unsupported",
            "Intel(R) Xeon(R) CPU E5-2630 v4 @ 2.20GHz": "unknown",
            "Intel(R) Celeron(R) N4020 CPU @ 1.10GHz": "unknown",
        }
        devs = [dev("H%d" % i, audit=audit(cpu=c)) for i, c in enumerate(cases)]
        got = {r["cpu_name"]: r["cpu_hint"] for r in self.go(*devs)["ranked"]}
        self.assertEqual(got, cases)

    def test_order_ready_then_not_known_by_cpu_hint_then_blocked(self):
        o = self.go(dev("B", audit=audit(ram=2 * GIB)), dev("U", audit=audit(cpu="Intel(R) Core(TM) i5-6500")),
                    dev("X", audit=audit(cpu="Intel(R) Xeon(R) Silver 4210")), dev("S"), dev("R", readiness="ready"))
        self.assertEqual([r["hostname"] for r in o["ranked"]], ["R", "S", "X", "U", "B"])
        self.assertEqual([r["rank"] for r in o["ranked"]], [1, 2, 3, 4, 5])

    def test_virtual_machine_and_ltsc_notes(self):
        r = self.go(dev(operatingSystem="Microsoft Windows 10 Enterprise N LTSC 10.0.19044",
                        audit=audit(maker="VMware, Inc.", model="VMware7,1")))["ranked"][0]
        self.assertTrue(r["virtual"] and r["ltsc"])
        self.assertEqual(len(r["notes"]), 2)

    def test_audit_not_read_is_not_known_and_counted(self):
        o = self.go(dev("N", audit=None), dev("Y"))
        n = [r for r in o["ranked"] if r["hostname"] == "N"][0]
        self.assertEqual((n["state"], n["reasons"], n["cpu_hint_reason"]), ("not_known", ["Hardware audit not read"], "hardware audit not read"))
        self.assertEqual((o["coverage"]["audits_read"], o["coverage"]["audits_not_read"]), (1, 1))
        self.assertEqual(o["coverage"]["cpu_unknown"], 0)

    def test_system_disk_is_c_only_and_uses_size(self):
        a = audit()
        a["logicalDisks"] = [{"diskIdentifier": "E:", "size": 1 * GIB}, {"diskIdentifier": "C:", "size": 100 * GIB}]
        self.assertEqual(self.go(dev(audit=a))["ranked"][0]["system_disk_gb"], 100.0)

    def test_memory_falls_back_to_module_sum(self):
        a = audit()
        a["systemInfo"]["totalPhysicalMemory"] = None
        a["physicalMemory"] = [{"size": 2 * GIB}, {"size": None}]
        self.assertEqual(self.go(dev(audit=a))["ranked"][0]["state"], "blocked")

    def test_stale_check_in_on_online_device_is_labelled_not_offline(self):
        o = self.go(dev("OLD", lastSeen=NOW - 72 * HOUR), dev("NEW"))
        old = [r for r in o["ranked"] if r["hostname"] == "OLD"][0]
        self.assertTrue(old["check_in_stale"])
        self.assertEqual(old["last_seen_ms"], NOW - 72 * HOUR)
        self.assertEqual(old["last_seen_age_hours"], 72.0)
        self.assertEqual((o["coverage"]["check_in_stale"], o["coverage"]["windows_10_online"]), (1, 2))

    def test_only_offline_has_its_own_verdict(self):
        o = self.go(dev("A", online=False), dev("B", online=False, audit=audit(ram=2 * GIB)), matched=40)
        self.assertEqual(o["verdict"]["code"], "only_offline")
        self.assertEqual(o["verdict"]["colour"], "orange")
        self.assertEqual(o["ranked"], [])
        self.assertEqual((o["coverage"]["offline_blocked"], o["coverage"]["matched"]), (1, 40))
        self.assertEqual(o["by_site"], [{"site": "S", "ready": 0, "not_known": 0, "blocked": 0, "offline": 2, "total": 2}])

    def test_flat_fields_still_work_without_audit(self):
        r = self.go(dev(audit=None, ram_bytes=2 * GIB, cores=4, system_disk_bytes=128 * GIB))["ranked"][0]
        self.assertEqual(r["state"], "blocked")

    def test_device_type_is_passed_through_never_used(self):
        r = self.go(dev(device_type="Main System Chassis"))["ranked"][0]
        self.assertEqual((r["device_type"], r["state"]), ("Main System Chassis", "not_known"))


if __name__ == "__main__":
    unittest.main()
