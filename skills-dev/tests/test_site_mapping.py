"""Unit tests for drmm-site-to-autotask-mapping-check/scripts/site_mapping.py. Run: python3 -m unittest discover -s tests"""
import unittest

from helpers import run


def site(name, cid, total=1, on_demand=False):
    return {"uid": "u-" + name, "name": name, "autotaskCompanyId": cid, "onDemand": on_demand, "devices": {"total": total, "online": 0}}


def go(sites, companies=None, **params):
    return run("drmm-site-to-autotask-mapping-check", "site_mapping.py",
               {"pages": {"read": 1, "complete": True}, "sites": sites, "companies": companies or {}, "params": params})


class SiteMapping(unittest.TestCase):
    def test_unmapped_own_and_on_demand(self):
        out = go([site("A", None, 2), site("B", "", 5), site("Corp", "0", 30), site("On demand", None, on_demand=True), site("C", "7")])
        self.assertEqual([r["site"] for r in out["unmapped"]], ["B", "A"])
        self.assertEqual(out["unmapped_devices"], 7)
        self.assertEqual([r["site"] for r in out["own_company"]], ["Corp"])
        self.assertEqual(len(out["on_demand"]), 1)

    def test_shared_and_similar(self):
        out = go([site("Harbor Labs", "184"), site("Harbor Labz", "343"), site("Branch 1", "9"), site("Other Co", "9")])
        self.assertEqual(out["shared_company"][0]["company_id"], "9")
        self.assertEqual([(x["a"]["site"], x["b"]["site"]) for x in out["similar_names"]], [("Harbor Labs", "Harbor Labz")])
        self.assertEqual(go([site("Harbor Labs", "1"), site("Harbor Labz", "2")], similar=0.95)["similar_names"], [])

    def test_name_differs_and_clear(self):
        out = go([site("Acme", "1"), site("Beta", "2")], companies={"u-Acme": "ACME  inc", "u-Beta": "beta"})
        self.assertEqual([r["site"] for r in out["name_differs"]], ["Acme"])
        self.assertEqual(go([site("Acme", "1"), site("Zulu", "2")])["verdict"]["code"], "clear")
        self.assertEqual(go([])["verdict"]["code"], "no_sites")


if __name__ == "__main__":
    unittest.main()
