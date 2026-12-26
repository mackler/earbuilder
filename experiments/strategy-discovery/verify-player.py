import json,re,subprocess
from pathlib import Path
index=json.loads(Path('review-key.json').read_text())
page=Path('review/index.html').read_text()
assert len(index)==11 and len({r['clip'] for r in index})==11
for asset in re.findall('src="([^"]+)"',page):assert (Path('review')/asset).is_file()
for r in index:
    track=Path('review')/r['clip']
    assert track.read_bytes()==(Path(r['origin'])/'listening'/r['file']).read_bytes()
    subprocess.run(['ffmpeg','-nostdin','-loglevel','error','-threads','1','-i',str(track),'-f','null','-'],check=True)
print('Verified eleven playback mappings, image assets and decodable MP3s.')
