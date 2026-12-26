"""Audit the files a listener receives, including decoded response intervals."""
import json
from html.parser import HTMLParser
from pathlib import Path
import re
import subprocess

class References(HTMLParser):
    def __init__(self):
        super().__init__()
        self.assets = []

    def handle_starttag(self, tag, attrs):
        src = dict(attrs).get('src')
        if src:
            self.assets.append(src)

tracks = json.loads(Path('audio-key.json').read_text())
verdicts = [json.loads(Path(f).read_text()) for f in ['verdicts.json','replication-verdicts.json']]
accepted = set.intersection(*[{v['id'] for v in verdict if v['verdict']=='pass'} for verdict in verdicts])
for directory, passed in [('review',True),('diagnostics',False)]:
    root = Path(directory)
    page = References()
    page.feed((root / 'index.html').read_text())
    assert all((root / asset).is_file() for asset in page.assets)
    selected = {r['file'] for r in tracks if (r['family'] in accepted)==passed}
    assert selected == {asset for asset in page.assets if asset.endswith('.mp3')}
results = []
for row in tracks:
    track = Path('listening') / row['file']
    proc = subprocess.run(['ffmpeg','-hide_banner','-i',str(track),'-af',
        'silencedetect=noise=-50dB:d=2.9','-f','null','-'],capture_output=True,text=True,check=True)
    intervals = [float(t) for t in re.findall(r'silence_duration: ([\d.]+)',proc.stderr)]
    assert intervals and max(intervals) >= row['pause']-0.05
    results.append({'file':row['file'],'decoded_quiet_intervals_seconds':intervals})
Path('media-checks.json').write_text(json.dumps(results,indent=2))
print(len(results), 'MP3 files decoded with a response interval; both player manifests verified')
