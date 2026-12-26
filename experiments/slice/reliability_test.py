"""Fault injection using artificial fixtures only. No model or corpus calls."""
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from storage import save, digest
from judgments import ReplayProvider, evaluate_reviews
from review_tool import collect
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/"feasibility"))
from render import render

class Reliability(unittest.TestCase):
    def test_malformed_response(self):
        with self.assertRaises(ValueError):
            ReplayProvider({"trial":{"decision":"pass"}}).judge("trial",{})
    def test_review_rates(self):
        records = {k:{"complete":True,"gates":{"necessity":h}} for k,h in
                   [("a","pass"),("b","fail"),("c","inconclusive")]}
        rates, differences = evaluate_reviews(records,{"a":"fail","b":"pass"})
        self.assertEqual(rates["false_rejection"],[1,1])
        self.assertEqual(rates["false_acceptance"],[1,1])
        self.assertEqual(rates["automatic_inconclusive"],[1,3])
        self.assertEqual(len(differences),2)
    def test_external_failure_and_malformed_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            item = dict(statement="S.",question="Q?",answer="A.")
            for executable, error in [("/bin/false",subprocess.CalledProcessError),
                                      ("/bin/true",ValueError)]:
                out = Path(tmp)/"a.mp3"
                with self.assertRaises(error):
                    render(item,"1",out,[executable,"model"],batch=True)
                self.assertFalse(out.exists())
    def test_timeout(self):
        from unittest.mock import patch
        with tempfile.TemporaryDirectory() as tmp:
            script = Path(tmp)/"slow"
            script.write_text("#!/bin/sh\nexec sleep 10\n")
            script.chmod(0o700)
            with patch.dict(os.environ, VOCAB_TOOL_TIMEOUT="0.05"):
                with self.assertRaises(subprocess.TimeoutExpired):
                    render(dict(statement="S",question="Q",answer="A"),"1",Path(tmp)/"a.mp3",
                           [str(script),"model"],batch=True)

if __name__=="__main__":
    unittest.main()
