import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from interchange import run_core

PASS='Independent Model Passed [Passed]'
class Admission(unittest.TestCase):
    def test_two_passes_reviewed(self):
        self.assertEqual(run_core(f'[{PASS},{PASS}]','admit','2').strip(),'Reviewed')
    def test_one_pass_awaits(self):
        self.assertEqual(run_core(f'[{PASS}]','admit','2').strip(),'AwaitingReview')
    def test_failure_needs_repair(self):
        self.assertEqual(run_core(f'[{PASS},Independent Model Failed [Passed]]','admit','2').strip(),'NeedsRepair')
    def test_bad_count_refused(self):
        with self.assertRaises(ValueError):run_core('[]','admit','x')
if __name__=='__main__':unittest.main()
