"""The required suite runs every real-browser script in scaffold/ (issue #8)."""
import os
import subprocess
import unittest
from pathlib import Path

BUILDER = Path(__file__).resolve().parents[1]


class BrowserSuite(unittest.TestCase):
    def test_required_suite_runs_every_smoke_script(self):
        scripts = sorted(p.name for p in (BUILDER / 'scaffold').glob('*_smoke.py'))
        self.assertGreaterEqual(len(scripts), 4, scripts)
        env = {k: v for k, v in os.environ.items() if k not in ('MAKEFLAGS', 'MAKELEVEL', 'MFLAGS')}
        out = subprocess.run(['make', '-n', '-s', '-C', str(BUILDER), 'test'],
                             capture_output=True, text=True, check=True, env=env).stdout
        lines = out.splitlines()
        for name in scripts:
            with self.subTest(script=name):
                self.assertTrue(
                    any('VOCAB_CORE=' in line and f'python3 scaffold/{name}' in line for line in lines),
                    f'make -C builder test does not run scaffold/{name} with VOCAB_CORE set')


if __name__ == '__main__':
    unittest.main()
