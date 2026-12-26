import unittest
from datetime import datetime, timezone
from unittest.mock import patch
import json
from pathlib import Path
from subscription_audit import load_registry, validate_payload, check_entry, raw_url, workflow_summary

class AuditTests(unittest.TestCase):
    def test_registry(self):
        data, entries = load_registry()
        self.assertEqual(len(entries), len(set(entries)))
        self.assertGreaterEqual(len(entries), 168)
        self.assertEqual(data["owner"], "qjw951215-collab")
        self.assertIn(("OpenClash-Loon-Rules", "stash-groups", "Stash-Nexitally-Groups.stoverride"), entries)
        self.assertIn(("stable-wallet-rules", "shadowrocket", "wallet.srmodule"), entries)
        self.assertIn(("Stash-Cards", "main", "v3/Cards.stoverride"), entries)

    def test_paths(self):
        expected = "https://raw.githubusercontent.com/qjw951215-collab/Loon-Rules/main/rules/01-AI.list"
        self.assertEqual(raw_url("qjw951215-collab", ("Loon-Rules", "main", "rules/01-AI.list")), expected)

    def test_payloads(self):
        validate_payload("a.list", b"# comment\nDOMAIN,example.org\n")
        validate_payload("a.stoverride", b"name: test\nproxy-groups:\n  - name: Proxy\n")
        validate_payload("b.stoverride", b"tiles:\n  - name: test\n")
        validate_payload("a.sgmodule", b"#!name=test\n[Rule]\nDOMAIN,example.org,PROXY")
        validate_payload("a.png", b"\x89PNG\r\n\x1a\nrest")
        validate_payload("a.html", b"<!doctype html><html></html>")
        for path, payload in [("a.list", b""), ("a.list", b"# only comment"), ("a.yaml", b"<html>missing</html>"),
                              ("a.sgmodule", b"not a module"), ("a.stoverride", b"name: missing"),
                              ("a.png", b"not a png")]:
            with self.subTest(path=path), self.assertRaises(ValueError):
                validate_payload(path, payload)

    @patch("subscription_audit.download", return_value=b"")
    def test_empty_endpoint(self, download):
        result = check_entry("qjw951215-collab", ("Loon-Rules", "main", "bad.list"))
        self.assertEqual(result[1], 0)
        self.assertEqual(result[2], "Empty file")

    @patch("subscription_audit.download", side_effect=[
        b'{"state":"active"}',
        b'{"workflow_runs":[{"name":"Sync","status":"completed","conclusion":"success","updated_at":"2026-12-26T04:00:00Z"}]}'
    ])
    def test_workflow_status(self, download):
        wf = dict(repository="Rules", file="sync.yml", name="Sync", interval_hours=4)
        _, message = workflow_summary("qjw951215-collab", wf, datetime(2026,12,26,6,tzinfo=timezone.utc))
        self.assertTrue(message.startswith("✅"))

    @patch("subscription_audit.download", side_effect=[
        b'{"state":"disabled_inactivity"}',
        b'{"workflow_runs":[]}'
    ])
    def test_workflow_warning(self, download):
        wf = dict(repository="Rules", file="sync.yml", name="Sync", interval_hours=4)
        _, message = workflow_summary("qjw951215-collab", wf, datetime(2026,12,26,6,tzinfo=timezone.utc))
        self.assertTrue(message.startswith("⚠️"))

if __name__ == "__main__":
    unittest.main()
