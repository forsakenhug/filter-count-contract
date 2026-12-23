import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from filter_count_contract import audit


def case(before, after, reported, name="sample"):
    return {"id": name, "input_rows": before,
            "result": {"asm": [{"text": "not in report"} for _ in range(after)], "filteredCount": reported}}


class CounterContractTests(unittest.TestCase):
    def test_character_count_bug(self):
        raw = ".main\n 0000 A9 01 LDA #1\nbuild finished"
        row = case(3, 2, 3 - len(raw))
        result, = audit({"cases": [row]})
        self.assertEqual(result["expected_filtered"], 1)
        self.assertLess(result["reported_filtered"], 0)
        row["result"]["filteredCount"] = 1
        self.assertFalse(audit({"cases": [row]}))

    def test_same_rows_even_when_output_text_grows(self):
        row = case(3, 2, 1)
        row["result"]["asm"][0]["text"] *= 100
        self.assertEqual(audit({"cases": [row]}), [])

    def test_zero_and_all_filtered(self):
        self.assertFalse(audit({"cases": [case(0, 0, 0), case(4, 0, 4, "all")]}))

    def test_positive_off_by_one_is_detected(self):
        self.assertEqual(audit({"cases": [case(4, 2, 1)]})[0]["expected_filtered"], 2)

    def test_expansion_is_an_explicit_scope_violation(self):
        self.assertEqual(audit({"cases": [case(1, 2, -1)]})[0]["reason"], "output-expands-input")

    def test_invalid_counts_and_duplicate_ids(self):
        for doc in ({"cases": [case(True, 0, 0)]}, {"cases": [case(0, 0, False)]},
                    {"cases": [case(0, 0, 0)] * 2}, {"cases": []}):
            with self.assertRaises(ValueError):
                audit(doc)

    def test_cli_does_not_print_assembly(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory, "snapshot.json")
            command = [sys.executable, str(Path(__file__).with_name("filter_count_contract.py")), str(path)]
            for doc, code in (({"cases": [case(3, 2, -20)]}, 1),
                              ({"cases": [case(3, 2, 1)]}, 0), ({}, 2)):
                path.write_text(json.dumps(doc), encoding="utf-8")
                process = subprocess.run(command, capture_output=True, text=True)
                self.assertEqual(process.returncode, code)
                self.assertNotIn("not in report", process.stdout)
