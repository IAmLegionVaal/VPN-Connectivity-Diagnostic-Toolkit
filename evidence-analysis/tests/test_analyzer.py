"""Synthetic behavior and CLI tests. Created by Dewald."""
import copy
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("analyzer", ROOT / "analyzer.py")
analyzer = importlib.util.module_from_spec(spec)
spec.loader.exec_module(analyzer)
FIXTURE = json.loads((ROOT / "fixtures" / "synthetic.json").read_text())
AS_OF = "2030-01-01T00:00:00Z"

class EvidenceTests(unittest.TestCase):
    def test_fixture_is_deterministic_and_not_mutated(self):
        before = copy.deepcopy(FIXTURE)
        result = analyzer.analyze(FIXTURE, as_of=AS_OF)
        self.assertEqual(result, analyzer.analyze(FIXTURE, as_of=AS_OF))
        self.assertEqual(before, FIXTURE)
        self.assertEqual(result["mode"], "offline-evidence")

    def test_rejects_wrong_envelopes(self):
        for data in ([], {}, {"schema_version":True,"records":[{}]},
                     {"schema_version":1,"records":[]}, {"schema_version":1,"records":[{}],"extra":1}):
            with self.subTest(data=data), self.assertRaises(analyzer.InputError):
                analyzer.analyze(data)

    def test_rejects_unknown_record_fields(self):
        data = copy.deepcopy(FIXTURE)
        data["records"][0]["unrecognized"] = "must not echo"
        with self.assertRaises(analyzer.InputError):
            analyzer.analyze(data)

    def test_timezone_required(self):
        with self.assertRaises(analyzer.InputError):
            analyzer.analyze(FIXTURE, as_of="2030-01-01T00:00:00")

    def test_duplicate_keys_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "input.json"
            path.write_text('{"schema_version":1,"schema_version":1,"records":[{}]}')
            with self.assertRaises(analyzer.InputError):
                analyzer.read_input(path)

    def test_cli_does_not_overwrite(self):
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / "report.json"
            target.write_text("KEEP")
            result = subprocess.run([sys.executable, str(ROOT / "analyzer.py"), str(ROOT / "fixtures/synthetic.json"), "--output", str(target)], capture_output=True, text=True)
            self.assertEqual(result.returncode, 2)
            self.assertEqual(target.read_text(), "KEEP")
            self.assertNotIn(str(target), result.stderr)

    def test_cli_valid_report(self):
        result = subprocess.run([sys.executable, str(ROOT / "analyzer.py"), str(ROOT / "fixtures/synthetic.json"), "--as-of", AS_OF], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["schema_version"], 1)

    def test_input_size_limit(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "large.json"
            path.write_bytes(b" " * (analyzer.MAX_BYTES + 1))
            with self.assertRaises(analyzer.InputError):
                analyzer.read_input(path)

    def test_rule_changes(self):
        cases = [('apex_answers_equal', True, 'apex_split_answer', False), ('www_answers_equal', False, 'www_split_answer', True), ('apex_answers_equal', None, 'apex_comparison_unknown', True)]
        for field, value, code, expected in cases:
            with self.subTest(field=field, value=value):
                data = copy.deepcopy(FIXTURE)
                data["records"][0][field] = value
                result = analyzer.analyze(data, as_of=AS_OF)
                codes = {f["code"] for f in result["results"][0]["findings"]}
                self.assertEqual(code in codes, expected)

if __name__ == "__main__":
    unittest.main()
