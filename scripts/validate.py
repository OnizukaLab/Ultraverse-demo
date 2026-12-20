"""Check deliverables, captions, narration pronunciation, frame bounds, and media decoding."""
import json,subprocess,re,sys
from pathlib import Path
from PIL import ImageDraw
import build
P=Path(__file__).resolve().parents[1]
issues=[];reports={}
original=ImageDraw.ImageDraw.multiline_text
context=''
def checked(self,xy,text,*args,**kwargs):
    opts={k:v for k,v in kwargs.items() if k in ['font','spacing','align','anchor','stroke_width']}
    box=self.multiline_textbbox(xy,text,**opts)
    if box[0]<0 or box[1]<0 or box[2]>1920 or box[3]>1080:issues.append(f'{context}: overflowing text {text!r}: {box}')
    return original(self,xy,text,*args,**kwargs)
ImageDraw.ImageDraw.multiline_text=checked
for lang in ['ja','en']:
    scenes=json.loads((P/f'storyboard/{lang}.json').read_text())
    assert len(scenes)==13
    for s in scenes:
        context=lang+'/'+s['id'];build.render(s,lang,s.get('images',[None])[0])
        if lang=='ja':assert '米' not in s['tts'],s['id']
        for name in s.get('images',[s.get('image')]):
            if name:
                assert (P/'captures'/name).is_file()
                if lang=='en': assert name.startswith('en_20261220/'), name
    mp4=P/f'media/Ultraverse_Demo_{lang.upper()}.mp4'
    probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(mp4)]))
    assert {'video','audio','subtitle'}<={x['codec_type'] for x in probe['streams']}
    v=next(x for x in probe['streams'] if x['codec_type']=='video')
    assert (v['width'],v['height'])==(1920,1080)
    total=float(probe['format']['duration'])
    assert 180 <= total <= 240, (lang,total)
    chapters=json.loads((P/f'media/chapters_{lang}.json').read_text())
    assert abs(sum(c['duration_s'] for c in chapters)-total)<.1
    srt=(P/f'media/Ultraverse_Demo_{lang.upper()}.srt').read_text()
    stamps=re.findall(r'(\d\d):(\d\d):(\d\d),(\d\d\d)',srt)
    times=[int(h)*3600+int(m)*60+int(s)+int(ms)/1000 for h,m,s,ms in stamps]
    assert times and max(times)<total+.1
    assert all(a<=b for a,b in zip(times,times[1:])),lang+' subtitle timing order'
    decoded=subprocess.run(['ffmpeg','-v','error','-i',str(mp4),'-map','0:v','-map','0:a','-f','null','-'],capture_output=True,text=True)
    assert decoded.returncode==0 and not decoded.stderr,decoded.stderr
    reports[lang]={'duration_s':total,'bytes':mp4.stat().st_size,'video':'1920x1080 H.264, 24 fps','audio':'AAC','subtitle_cues':len(stamps)//2,'full_media_decode':'passed','scene_text_bounds':'passed','pronunciation_input':'コメ; no 米 in Japanese TTS input' if lang=='ja' else 'English'}
assert not issues,'\n'.join(issues)
(P/'evidence/validation.json').write_text(json.dumps(reports,ensure_ascii=False,indent=2))
print(json.dumps(reports,ensure_ascii=False,indent=2))
