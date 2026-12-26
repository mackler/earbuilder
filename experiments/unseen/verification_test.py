"""Test masking and the independent-review gate on synthetic decisions only."""
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from review import run
from solve import infer

class CrossChecks(unittest.TestCase):
    def test_ambiguous_or_missing(self):
        self.assertEqual(infer("X.",{"x":{"Hovoriaci.","Oslovený."}}),"inconclusive")
        self.assertEqual(infer("[…].",{}),"inconclusive")

    def test_blind_order(self):
        directory=Path(__file__).parent/"run/train"
        n=len(json.loads((directory/"blind.json").read_text()))
        with tempfile.TemporaryDirectory() as tmp:
            output=Path(tmp)/"mock.json"
            def ask(prompt):
                if "yes/no" in prompt: return "yes"
                if "unknown" in prompt: return "mock initial answer"
                if "pass/fail" in prompt: return "inconclusive"
                return "fixture only"
            def display(text):
                if text.startswith("MODEL"):
                    self.assertEqual(len(json.loads(output.read_text())),n)
            run(directory,output,"fixture-test",ask,display)
            self.assertTrue(all(x["complete"] for x in json.loads(output.read_text()).values()))

if __name__=="__main__": unittest.main()
