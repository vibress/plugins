import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HELLO_PUBLIC = ROOT / "examples" / "hello-public"


class ReferenceExamplesTests(unittest.TestCase):
    def test_hello_public_files_exist(self):
        self.assertTrue((HELLO_PUBLIC / "README.md").is_file())
        self.assertTrue((HELLO_PUBLIC / "src" / "index.ts").is_file())
        self.assertTrue((HELLO_PUBLIC / "package.json").is_file())
        self.assertTrue((HELLO_PUBLIC / "tsconfig.json").is_file())

    def test_hello_public_package_matches_entrypoint(self):
        pkg = json.loads((HELLO_PUBLIC / "package.json").read_text(encoding="utf-8"))
        self.assertTrue(pkg["private"])
        self.assertEqual(pkg["type"], "module")
        self.assertEqual(pkg["main"], "./dist/index.mjs")
        self.assertIn("@vibress/plugin-sdk", pkg["peerDependencies"])
        peer = pkg["peerDependencies"]["@vibress/plugin-sdk"]
        self.assertIn("^1.0.0", peer)
        self.assertIn("1.2.0-rc.2", peer)
        source = (HELLO_PUBLIC / "src" / "index.ts").read_text(encoding="utf-8")
        self.assertIn('entrypoint: "dist/index.mjs"', source)

    def test_hello_public_uses_only_public_plugin_sdk_import(self):
        source = (HELLO_PUBLIC / "src" / "index.ts").read_text(encoding="utf-8")
        imports = re.findall(r"""from\s+["']([^"']+)["']""", source)
        self.assertEqual(imports, ["@vibress/plugin-sdk"])
        self.assertIn('id: "hello-public"', source)
        self.assertIn('vibressApiVersion: "1.0.0"', source)
        self.assertIn('publishedLocales: ["en", "ar"]', source)

    def test_provenance_is_documented(self):
        readme = (ROOT / "examples" / "README.md").read_text(encoding="utf-8")
        self.assertIn("9b45e0278845c80448744e3a3926ef91d0acdab7", readme)


if __name__ == "__main__":
    unittest.main()
