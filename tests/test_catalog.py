import copy
import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import check_catalog as c

class CatalogTests(unittest.TestCase):
    def setUp(self):
        self.row = dict(id="sample", version="1.0.0", sourceRevision="a"*40,
                        artifactSha256="b"*64, license="MIT", capabilities=["content.read"],
                        status="candidate", review=dict(coreRevision="c"*40,
                        gates={g: dict(result="not-run", evidenceSha256=None) for g in c.GATES}))
        self.data = dict(schemaVersion=1, coreTag="main", sdkApiVersion="1.0.0",
                         sdkPackageVersion="1.2.0-rc.2", candidates=[self.row])
    def test_valid(self):
        self.assertEqual(c.lint(self.data), {"candidates":1,"approved":0})
    def test_no_approval(self):
        self.row["status"]="published"
        with self.assertRaises(ValueError): c.lint(self.data)
    def test_sdk_version(self):
        self.data["sdkApiVersion"]="1.1.0"
        with self.assertRaises(ValueError): c.lint(self.data)
    def test_unknown_capability(self):
        self.row["capabilities"]=["content:read"]
        with self.assertRaises(ValueError): c.lint(self.data)
    def test_extension_capabilities_accepted(self):
        self.row["capabilities"]=["extension.routes.public","extension.routes.admin","admin.navigation"]
        self.assertEqual(c.lint(self.data), {"candidates":1,"approved":0})
    def test_duplicate_capability(self):
        self.row["capabilities"]*=2
        with self.assertRaises(ValueError): c.lint(self.data)
    def test_duplicate_candidate(self):
        self.data["candidates"].append(copy.deepcopy(self.row))
        with self.assertRaises(ValueError): c.lint(self.data)
    def test_incomplete_review(self):
        self.row["review"]["gates"].pop(next(iter(c.GATES)))
        with self.assertRaises(ValueError): c.lint(self.data)
    def test_evidence_required(self):
        self.row["review"]["gates"]["secrets"]["result"]="reported-pass"
        with self.assertRaises(ValueError): c.lint(self.data)
    def test_all_reported_still_not_approved(self):
        for item in self.row["review"]["gates"].values():
            item.update(result="reported-pass", evidenceSha256="d"*64)
        self.assertEqual(c.lint(self.data)["approved"],0)
    def test_duplicate_json(self):
        with self.assertRaises(ValueError): c.unique([("id",1),("id",2)])

if __name__ == "__main__": unittest.main()
