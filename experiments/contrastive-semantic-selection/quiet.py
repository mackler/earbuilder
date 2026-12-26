from pathlib import Path
import subprocess,re,json
rows=json.loads(Path('audio-key.json').read_text());report=[]
for r in rows:
    f=Path('listening',r['file'])
    cmd=['ffmpeg','-hide_banner','-i',str(f),'-af','silencedetect=n=-45dB:d=1.5','-f','null','-']
    result=subprocess.run(cmd,capture_output=True,text=True,check=True)
    intervals=[(float(a)-float(b),float(a)) for a,b in re.findall(r'silence_end: ([\d.]+) \| silence_duration: ([\d.]+)',result.stderr)]
    inside=[(a,b) for a,b in intervals if a>0.2 and b<r['seconds']-.1 and b-a>=r['pause']-.15]
    assert inside,f
    report.append(dict(file=f.name,response_silence=inside))
Path('audio-pause-check.json').write_text(json.dumps(report,indent=2))
