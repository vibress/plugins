"""Offline editorial plugin catalog lint; never load plugin code."""
import json
import re
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
CAPABILITIES = set([
    "content.read",
    "content.write",
    "posts.read",
    "media.read",
    "media.write",
    "publication.read",
    "publication.write",
    "settings.read",
    "settings.read-own",
    "settings.write-own",
    "email.send",
    "webhook.emit",
    "webhooks.register",
    "analytics.read",
    "events.subscribe",
    "events.read",
    "storage.provider",
    "admin.navigation",
    "extension.entitlements.plan.read",
    "extension.member_storage.read",
    "extension.member_storage.write",
    "extension.members.self.read",
    "extension.routes.admin",
    "extension.routes.member",
    "extension.routes.public",
    "extension.storage.read",
    "extension.storage.write",
])
GATES = set(["source-rights","sdk-boundary","capabilities","secrets","publication-isolation","lifecycle-failure","supply-chain","operator-review"])

def require(ok, message):
    if not ok:
        raise ValueError(message)

def unique(pairs):
    result = {}
    for k, v in pairs:
        require(k not in result, "Duplicate JSON key")
        result[k] = v
    return result

def match(pattern, value):
    return isinstance(value, str) and len(value) <= 255 and re.fullmatch(pattern, value, re.ASCII)

def lint(data):
    require(isinstance(data, dict) and set(data) == {"schemaVersion", "coreTag", "sdkApiVersion", "sdkPackageVersion", "candidates"}, "Invalid catalog")
    require(type(data["schemaVersion"]) is int and data["schemaVersion"] == 1 and
            (data["coreTag"], data["sdkApiVersion"], data["sdkPackageVersion"]) == ("main", "1.0.0", "1.2.0-rc.2"), "Unsupported SDK baseline")
    require(isinstance(data["candidates"], list), "Invalid candidates")
    seen = set()
    for row in data["candidates"]:
        require(isinstance(row, dict) and set(row) == {"id", "version", "sourceRevision", "artifactSha256", "license", "capabilities", "status", "review"}, "Invalid candidate")
        require(match(r"[a-z0-9]+(?:-[a-z0-9]+)*", row["id"]) and match(r"(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)", row["version"]), "Invalid identity")
        key = (row["id"], row["version"])
        require(key not in seen, "Duplicate candidate")
        seen.add(key)
        require(match(r"[0-9a-f]{40}", row["sourceRevision"]) and match(r"[0-9a-f]{64}", row["artifactSha256"]), "Invalid digest or revision")
        require(isinstance(row["license"], str) and 0 < len(row["license"].strip()) <= 100, "License required")
        caps = row["capabilities"]
        require(isinstance(caps, list) and all(isinstance(x, str) and x in CAPABILITIES for x in caps), "Unknown capability")
        require(len(caps) == len(set(caps)), "Duplicate capability")
        require(row["status"] == "candidate", "Publication not supported")
        review = row["review"]
        require(isinstance(review, dict) and set(review) == {"coreRevision", "gates"}, "Invalid review")
        require(match(r"[0-9a-f]{40}", review["coreRevision"]), "Invalid Core revision")
        gates = review["gates"]
        require(isinstance(gates, dict) and set(gates) == GATES, "Incomplete review")
        for item in gates.values():
            require(isinstance(item, dict) and set(item) == {"result", "evidenceSha256"}, "Invalid gate")
            require(item["result"] in ("not-run", "reported-pass", "reported-fail"), "Invalid result")
            require(item["evidenceSha256"] is None if item["result"] == "not-run" else match(r"[0-9a-f]{64}", item["evidenceSha256"]), "Evidence required for reported result")
    return {"candidates": len(seen), "approved": 0}

def main():
    try:
        path = ROOT / "catalog/plugins.json"
        with path.open("rb") as f:
            raw = f.read(1048577)
        require(len(raw) <= 1048576, "Catalog too large")
        print(json.dumps(lint(json.loads(raw, object_pairs_hook=unique))))
    except (ValueError, OSError) as e:
        print(f"Catalog check failed: {e}", file=sys.stderr)
        return 1
    return 0

if __name__ == "__main__":
    sys.exit(main())
