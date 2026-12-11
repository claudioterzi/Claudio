"""Mutation controls for the exact unified candidate checked into this branch."""
import copy
import importlib.util
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("canon_validator", ROOT / "scripts" / "verify_canon_index.py")
validator = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(validator)


class CanonIndexTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads((ROOT / "docs" / "CANON_INDEX.json").read_text(encoding="utf-8"))

    def reject(self, change):
        modified = copy.deepcopy(self.data)
        change(modified)
        self.assertTrue(validator.validate(modified))

    def test_valid(self):
        self.assertEqual(validator.validate(self.data), [])

    def test_stale_publication_status(self):
        self.reject(lambda d: d.update(status="CANDIDATE_LOCAL_NOT_PUBLISHED"))

    def test_published_is_not_canonical(self):
        self.reject(lambda d: d.update(status="CANONICAL"))

    def test_duplicate(self):
        self.reject(lambda d: d["documents"].append(d["documents"][0]))

    def test_invalid_hash(self):
        self.reject(lambda d: d["documents"][0].update(blob_sha1="invalid"))

    def test_unknown_reference(self):
        self.reject(lambda d: d["claims"][0]["source_ids"].append("DOES-NOT-EXIST"))

    def test_promotion(self):
        modified = copy.deepcopy(self.data)
        doc = next(d for d in modified["documents"] if d["index_status"] == "CANDIDATE")
        doc["index_status"] = "CANONICAL"
        # Balance counts to isolate the forbidden-promotion guard.
        modified["counts"]["candidate"] -= 1
        self.assertEqual(validator.validate(modified), ["forbidden promotion: " + doc["id"]])

    def test_unapproved_exception(self):
        self.reject(lambda d: d["documents"][0].update(index_status=validator.LOCAL, canonical_note="claimed"))

    def test_count(self):
        self.reject(lambda d: d["counts"].update(primary_repository=0))

    def test_path_escape(self):
        self.reject(lambda d: d["documents"][0].update(path="../README.md"))

    def test_approval_conflict_retained(self):
        self.reject(lambda d: d["promotion_conflict"].update(status="closed"))

    def test_private_export(self):
        self.reject(lambda d: d["governance"]["raffaello"].update(private_memory_export=True))


if __name__ == "__main__":
    unittest.main()
