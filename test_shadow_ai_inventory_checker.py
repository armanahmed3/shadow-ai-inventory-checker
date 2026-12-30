import json, os, unittest
from shadow_ai_inventory_checker import check_inventory, main
FIXTURE=os.path.join(os.path.dirname(__file__),"fixtures","company-ai-inventory.json")
CLEAN={"organisation":"co","apps":[
 {"name":"Notes AI","approved":True,"oauth_scopes":["calendar.read"],"account_type":"company",
  "owner":"ops-lead","vendor_known":True,"data_egress":True,"last_used_days":3}]}
class InventoryTests(unittest.TestCase):
    def fixture(self):
        with open(FIXTURE,encoding="utf-8") as fh: return json.load(fh)
    def test_fixture_exposed_high_risk(self):
        r=check_inventory(self.fixture()); self.assertEqual(r["verdict"],"EXPOSED")
        self.assertEqual(r["score"],100)
    def test_clean_inventory_governed(self):
        r=check_inventory(CLEAN); self.assertEqual(r["verdict"],"GOVERNED"); self.assertEqual(r["score"],0)
    def test_unapproved_flagged(self):
        self.assertEqual(check_inventory(self.fixture())["unapproved_apps"],2)
    def test_broad_scopes_flagged(self):
        r=check_inventory(self.fixture()); self.assertEqual(r["broad_scope_apps"],2)
        self.assertTrue(any("broad OAuth" in f for f in r["findings"]))
    def test_personal_accounts_flagged(self):
        self.assertEqual(check_inventory(self.fixture())["personal_account_apps"],2)
    def test_ownerless_flagged(self):
        self.assertEqual(check_inventory(self.fixture())["ownerless_apps"],2)
    def test_unknown_vendor_egress_flagged(self):
        self.assertEqual(check_inventory(self.fixture())["unknown_vendor_egress"],2)
    def test_stale_access_flagged(self):
        self.assertEqual(check_inventory(self.fixture())["stale_access_apps"],1)
    def test_approved_owned_is_positive_note(self):
        r=check_inventory(self.fixture())
        self.assertTrue(any("approved with a named owner" in n for n in r["notes"]))
    def test_single_unapproved_is_review(self):
        p={"apps":[{"name":"X","approved":False,"oauth_scopes":["calendar.read"],
                    "account_type":"company","owner":"sam","vendor_known":True,
                    "data_egress":False,"last_used_days":1}]}
        r=check_inventory(p); self.assertEqual(r["score"],20); self.assertEqual(r["verdict"],"GOVERNED")
        p["apps"][0]["owner"]=None
        self.assertEqual(check_inventory(p)["verdict"],"REVIEW")
    def test_known_vendor_egress_ok(self):
        p=json.loads(json.dumps(CLEAN)); self.assertEqual(check_inventory(p)["unknown_vendor_egress"],0)
    def test_empty_inventory_warns(self):
        r=check_inventory({"apps":[]})
        self.assertTrue(any("nobody has looked" in n for n in r["notes"]))
    def test_empty_payload_no_crash(self):
        self.assertIn(check_inventory({})["verdict"],("GOVERNED","REVIEW","EXPOSED"))
        self.assertIn(check_inventory(None)["verdict"],("GOVERNED","REVIEW","EXPOSED"))
    def test_main_exit_code_exposed(self):
        self.assertEqual(main([FIXTURE]),2)
if __name__=="__main__": unittest.main()
