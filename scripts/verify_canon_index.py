"""Read-only validation of R3 candidate indexes; never promotes a document."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys
import urllib.parse
import urllib.request

HEX40 = re.compile(r"[0-9a-f]{40}")
REPO = re.compile(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+")
LOCAL = "canonical-approved-in-principle-local"
APPROVED_PATHS = {"R3_AI_BOOTSTRAP.md", "public/r3-ai-bootstrap.json", "PROGETTO_R3.md"}
PRIMARY = "claudioterzi/claudio"


def valid_path(value):
    return isinstance(value, str) and bool(value) and all(
        part not in ("", ".", "..") for part in value.split("/")
    ) and not any(c in value for c in "\\?#\x00\r\n")


def validate(data):
    errors = []
    def require(condition, message):
        if not condition:
            errors.append(message)
    try:
        require(data["schema"] == "R3_CANON_INDEX_CANDIDATE/1.0", "schema")
        require(data["status"] == "CANDIDATE_SUBMITTED_FOR_REVIEW", "candidate status changed")
        docs, claims, missing, counts = (data[k] for k in ("documents", "claims", "missing", "counts"))
        ids, keys, approved, claim_ids = set(), set(), set(), set()
        primary = candidates = local = 0
        for doc in docs:
            i, repo, path, commit = (doc[k] for k in ("id", "repository", "path", "commit"))
            key = (repo.lower(), path, commit)
            require(i not in ids, "duplicate document ID: " + i)
            require(key not in keys, "duplicate source: " + i)
            ids.add(i); keys.add(key)
            require(bool(REPO.fullmatch(repo)) and all(p not in (".", "..") for p in repo.split("/")), "invalid repository: " + i)
            require(valid_path(path), "invalid path: " + i)
            require(bool(HEX40.fullmatch(commit)), "invalid commit: " + i)
            require(bool(HEX40.fullmatch(doc["blob_sha1"])), "invalid blob SHA: " + i)
            require(doc["source_url"] == f"https://github.com/{repo}/blob/{commit}/{path}", "source URL mismatch: " + i)
            require(doc["authority"] == "SOURCE_SPECIFIC_NOT_PROMOTED", "authority escalation: " + i)
            require(doc["classification"] == "PUBLIC_REFERENCE_ONLY", "non-public reference: " + i)
            require(doc["live_status"] == "NOT_INFERRED", "live status inferred: " + i)
            primary += repo.lower() == PRIMARY
            status = doc["index_status"]
            if status == "CANDIDATE":
                candidates += 1
            elif status == LOCAL:
                local += 1
                approved.add(path)
                require(repo.lower() == PRIMARY and path in APPROVED_PATHS and bool(doc.get("canonical_note")), "unapproved local exception: " + i)
            else:
                errors.append("forbidden promotion: " + i)
        for claim in claims:
            i = claim["id"]
            require(i not in claim_ids, "duplicate claim: " + i)
            claim_ids.add(i)
            require(set(claim["source_ids"]) <= ids, "unknown claim source: " + i)
            require(claim["canonical_promotion"] is False, "claim promotion: " + i)
            require(claim["classification"] == "PUBLIC_REFERENCE_ONLY", "non-public claim: " + i)
        for item in missing:
            require(item["status"] == "RECOVERY_PENDING" and item.get("substitute") is None, "recovery item silently replaced")
        expected = {"sources": len(docs), "primary_repository": primary, "external_repository": len(docs)-primary, "claims": len(claims), "missing": len(missing)}
        if "candidate" in counts or local:
            expected["candidate"] = candidates
            expected["canonical_approved_in_principle_local"] = local
        if "unresolved_conflicts" in data:
            expected["unresolved_conflicts"] = len(data["unresolved_conflicts"])
        for key, n in expected.items():
            require(type(counts.get(key)) is int and counts[key] == n, "count mismatch: " + key)
        gov = data["governance"].get("raffaello", data["governance"])
        require(gov["no_auto_promotion"] is True and gov["private_memory_export"] is False, "governance changed")
        if local:
            conflict = data["promotion_conflict"]
            require(approved == APPROVED_PATHS and local == len(APPROVED_PATHS), "local exceptions changed")
            require(set(conflict["documents"]) == approved and conflict["status"] == "aperto", "promotion conflict lost")
            require(data["approval"]["approved_by"] == "Claudio Terzi", "local approval attribution missing")
    except (KeyError, TypeError, AttributeError, ValueError) as exc:
        errors.append("invalid structure: " + type(exc).__name__)
    return errors


def verify_remote(data):
    errors = []
    for doc in data["documents"]:
        url = "https://raw.githubusercontent.com/" + doc["repository"] + "/" + doc["commit"] + "/" + urllib.parse.quote(doc["path"], safe="/")
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "R3-canon-verifier/1.1"})
            with urllib.request.urlopen(req, timeout=15) as response:
                payload = response.read(10_000_001)
            if len(payload) > 10_000_000:
                raise ValueError("size limit")
            # Git object ID for compatibility only; not a cryptographic security guarantee.
            digest = hashlib.sha1(b"blob " + str(len(payload)).encode() + b"\0" + payload, usedforsecurity=False).hexdigest()
            if digest != doc["blob_sha1"]:
                errors.append(doc["id"] + ": blob mismatch")
        except (OSError, ValueError) as exc:
            errors.append(doc["id"] + ": remote verification failed: " + type(exc).__name__)
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("index", nargs="?", default=str(Path(__file__).resolve().parents[1] / "docs" / "CANON_INDEX.json"))
    parser.add_argument("--online", action="store_true", help="recompute public Git blob hashes; no credentials")
    args = parser.parse_args()
    try:
        data = json.loads(Path(args.index).read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        print("Invalid index:", type(exc).__name__)
        return 2
    errors = validate(data)
    print("Structural errors:", len(errors))
    if args.online and not errors:
        remote = verify_remote(data)
        print("Remote byte/hash errors:", len(remote))
        errors.extend(remote)
    else:
        print("Remote verification: NOT RUN")
    for error in errors:
        print("ERROR:", error)
    print("No canonical promotion or runtime attestation performed.")
    return int(bool(errors))


if __name__ == "__main__":
    sys.exit(main())
