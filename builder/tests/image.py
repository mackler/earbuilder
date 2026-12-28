"""Static checks of Earbuilder's image definition; the real build needs the owner on the host."""
import re,unittest
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]
DOCKERFILE=(REPO/'container/Dockerfile').read_text(encoding='utf-8')
REQUIREMENTS=(REPO/'container/python-requirements.txt').read_text(encoding='utf-8')

def joined(text):return re.sub(r'\\\n',' ',text)
def apt_packages():
    found=re.search(r'apt-get install -y --no-install-recommends((?:\s+[a-z0-9.+-]+|\s+#[^\n]*)*)',joined(DOCKERFILE))
    return set(found.group(1).split()) if found else set()
def pins():
    return [l for l in REQUIREMENTS.splitlines() if l.strip() and not l.lstrip().startswith('#')]

class Image(unittest.TestCase):
    def test_apt_packages(self):
        self.assertLessEqual({'ghc','python3-pil','ffmpeg','python3-numpy','python3-scipy','python3-pip',
                              'chromium','chromium-driver','python3-selenium'},apt_packages())
    def test_soundfile_once(self):
        self.assertEqual(('python3-soundfile' in apt_packages())+any(p.startswith('soundfile==') for p in pins()),1)
    def test_onnx_once(self):
        self.assertEqual(('python3-onnx' in apt_packages())+any(p.startswith('onnx==') for p in pins()),1)
    def test_pins(self):
        lines=REQUIREMENTS.splitlines()
        self.assertIn('piper-tts==1.9.2',pins());self.assertIn('onnxruntime==1.32.0',pins())
        for i,line in enumerate(lines):
            if line.strip() and not line.lstrip().startswith('#'):
                self.assertRegex(line,r'^[A-Za-z0-9._-]+==[A-Za-z0-9.]+$')
                self.assertTrue(i>0 and lines[i-1].startswith('#') and 'licence' in lines[i-1],line)
    def test_layout(self):
        self.assertIn('COPY python-requirements.txt',DOCKERFILE)
        self.assertTrue(any('pip install' in l and '--break-system-packages' in l and '-r' in l
                            for l in joined(DOCKERFILE).splitlines()))
        self.assertTrue(any(l.startswith('RUN') and 'command -v piper' in l for l in joined(DOCKERFILE).splitlines()))
        self.assertEqual(re.findall(r'^USER\s+(\S+)',DOCKERFILE,re.M)[-1],'node')

if __name__=='__main__':unittest.main()
