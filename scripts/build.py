#!/usr/bin/env python3
"""Render bilingual narrated demo videos from storyboard and unchanged captures."""
import argparse,asyncio,json,os,subprocess,math,textwrap,hashlib
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import edge_tts
P=Path(__file__).resolve().parents[1]
W,H=1920,1080
BG='#0b1324';CARD='#15243a';WHITE='#f0f5fc';MUTED='#a4b7cf';TEAL='#50ddc1';BLUE='#659fff';RED='#ff8594';DIM='#34465d'
FONT=os.getenv('ULTRAVERSE_FONT','/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc')
BOLD=os.getenv('ULTRAVERSE_FONT_BOLD','/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc')
def font(n,b=False):return ImageFont.truetype(BOLD if b else FONT,n)
def text(d,x,y,s,n=34,c=WHITE,b=False):d.multiline_text((x,y),s,font=font(n,b),fill=c,spacing=12)
def fitted(d,x,y,s,width,n=34,c=WHITE,b=False):
    while max(d.textlength(t,font=font(n,b)) for t in s.split('\n'))>width and n>20:n-=1
    text(d,x,y,s,n,c,b)
def wrap(d,s,width,n=34):
    lines=[]
    for para in s.split('\n'):
        units=para.split(' ') if ' ' in para and not any('\u3040'<=c<='\u9fff' for c in para) else list(para)
        sep=' ' if len(units)>1 and units!=list(para) else ''
        line=''
        for u in units:
            trial=line+sep+u if line else u
            if d.textlength(trial,font=font(n))>width and line:lines.append(line);line=u
            else:line=trial
        lines.append(line)
    return '\n'.join(lines)
def box(d,xy,fill=CARD,outline=None):d.rounded_rectangle(xy,20,fill=fill,outline=outline,width=3)
def arrow(d,a,b,c=TEAL,width=5):
    d.line([a,b],fill=c,width=width);ang=math.atan2(b[1]-a[1],b[0]-a[0]);r=16
    d.polygon([b,(b[0]-r*math.cos(ang-.5),b[1]-r*math.sin(ang-.5)),(b[0]-r*math.cos(ang+.5),b[1]-r*math.sin(ang+.5))],fill=c)
def node(d,x,y,w,h,label,c=TEAL,n=30):
    box(d,(x,y,x+w,y+h),CARD,c);fitted(d,x+20,y+(h-n)//2-7,label,w-40,n,c,True)
def render(s,lang,image=None):
    ja=lang=='ja';im=Image.new('RGB',(W,H),BG);d=ImageDraw.Draw(im)
    text(d,80,32,'ULTRAVERSE  /  REPAIR THE PAST',23,TEAL,True)
    fitted(d,80,90,s['title'],1760,54,b=True)
    fitted(d,80,174,s['sub'],1760,29,MUTED)
    d.line((80,230,1840,230),fill=DIM,width=2)
    text(d,80,1030,'Onizuka Lab  •  Demo revision: 2026-12-20  •  Captures: '+s.get('capture_date','2026-12-09'),20,MUTED)
    text(d,1770,1030,s['id']+' / '+str(s.get('scene_count',22)),20,MUTED)
    k=s['kind']
    if k=='hero':
        text(d,100,340,'ULTRAVERSE',110,TEAL,True)
        fitted(d,110,535,'過去へ戻る   →   DB修復   →   新しい現在' if ja else 'Go back in the past  →  Repair  →  Go back to the future',1700,48,b=True)
        text(d,110,670,'DB universe A'+' '*12+'→'+' '*12+'DB universe B',46,BLUE)
        text(d,110,850,'原理  /  二層の依存関係  /  実演・実測' if ja else 'Principle  /  Two levels of dependencies  /  Recorded demonstration',32,MUTED)
    elif k=='cards':
        for j,(label,value,desc) in enumerate(s['body']):
            x=80+j*600;box(d,(x,340,x+560,790))
            fitted(d,x+32,380,label,496,29,MUTED)
            fitted(d,x+32,492,value,496,46,TEAL,True)
            text(d,x+32,610,wrap(d,desc,492,30),30)
    elif k=='booking':
        a=s['body'];node(d,80,330,510,170,a[0],RED,34)
        text(d,105,525,a[1],26,MUTED)
        arrow(d,(600,415),(720,415),RED)
        node(d,740,330,1100,170,a[2],BLUE,40)
        text(d,110,700,a[3],43,WHITE,True)
        text(d,110,795,a[4],36,TEAL)
        text(d,110,940,'概念例：予約の不整合がコミットされたケース' if ja else 'Conceptual example: an inconsistent booking has already committed',23,MUTED)
    elif k=='timeline':
        phase=s['phase'];xs=[100,590,1110,1580]
        for x in xs:d.line((x+100,315,x+100,860),fill='#203149',width=2)
        text(d,100,265,'過去の状態' if ja else 'Past state',27,MUTED)
        text(d,590,265,'修正対象' if ja else 'Target',27,MUTED)
        text(d,1110,265,'後続処理' if ja else 'Later work',27,MUTED)
        text(d,1580,265,'現在' if ja else 'Present',27,MUTED)
        labels=['DB','誤った取引' if ja else 'Error','依存する処理' if ja else 'Dependent work','Universe A']
        for j,(x,l) in enumerate(zip(xs,labels)):
            node(d,x,355,250,120,l,RED if j==1 else BLUE,27)
            if j<3:arrow(d,(x+260,415),(xs[j+1]-10,415),BLUE)
        arrow(d,(1700,510),(240,510),TEAL)
        fitted(d,430,530,'① 過去へ戻る：修正対象より前の状態を復元' if ja else '1. Go back: restore a state before the target',1130,29,TEAL)
        arrow(d,(225,585),(225,665),TEAL)
        node(d,100,680,250,120,'DB',TEAL,32)
        if phase>=2:
            arrow(d,(360,740),(580,740));node(d,590,680,250,120,'修復した取引' if ja else 'Repaired tx',TEAL,28)
        if phase>=3:
            arrow(d,(850,740),(1100,740));node(d,1110,680,250,120,'選択的再実行' if ja else 'Selective replay',TEAL,26)
            arrow(d,(1370,740),(1570,740));node(d,1580,680,250,120,'Universe B',TEAL,29)
        fitted(d,100,890,('② 修正・追加・削除' if phase==2 else '③ 影響を再計算 → 新しい現在のDB' if phase==3 else '元の履歴から、修復した履歴へ分岐する') if ja else ('2. Modify / insert / delete' if phase==2 else '3. Recompute consequences → a new present-day database' if phase==3 else 'Branch from the original history to a repaired history'),1740,37,TEAL,True)
        text(d,100,960,'概念図：元の現在と、修復後の現在を比較' if ja else 'Conceptual diagram: compare the original and repaired present',23,MUTED)
    elif k=='flow':
        a=s['body'];box(d,(80,280,1300,950),CARD)
        text(d,110,300,'1 TRANSACTION',25,BLUE,True)
        node(d,125,395,490,110,a[0],BLUE,28);node(d,125,620,490,110,a[1],BLUE,28)
        arrow(d,(370,515),(370,610),BLUE)
        arrow(d,(625,450),(730,450),BLUE)
        node(d,750,395,510,110,a[2],TEAL,29)
        arrow(d,(880,515),(880,615));text(d,895,545,'YES',23,TEAL)
        node(d,750,625,410,100,a[3],TEAL,31)
        arrow(d,(1220,515),(1220,805),MUTED);text(d,1130,750,'NO',23,MUTED)
        node(d,750,820,510,90,a[4],MUTED,28)
        arrow(d,(1320,590),(1390,590))
        box(d,(1410,370,1840,820),CARD,TEAL)
        text(d,1445,425,'SQL',70,TEAL,True);text(d,1445,530,'PROCEDURE',38,TEAL,True)
        text(d,1445,650,'SELECT\nIF / ELSE\nUPDATE',30)
        fitted(d,100,972,a[5],1700,27,MUTED)
    elif k=='dependency':
        a=s['body'];positions=[(90,510),(470,510),(930,330),(930,690),(1450,690)]
        for j,(x,y) in enumerate(positions):node(d,x,y,340,120,a[j],TEAL,30)
        arrow(d,(440,570),(460,570));arrow(d,(820,550),(920,390));arrow(d,(820,590),(920,750));arrow(d,(1280,750),(1440,750))
        text(d,810,470,'WRITE → READ',22,MUTED)
        text(d,1300,645,'WRITE → READ',22,MUTED)
        for j in range(5):box(d,(100+j*345,870,405+j*345,920),DIM)
        text(d,100,940,a[5]+'  —  '+('再実行を省略' if ja else 'skip replay'),25,MUTED)
        fitted(d,100,260,a[6],1730,32,WHITE,True)
        text(d,100,990,'概念図：独立な枝は並列実行可能' if ja else 'Conceptual diagram: independent branches can run in parallel',21,MUTED)
    elif k.startswith('screen'):
        shot=Image.open(P/'captures'/(image or s['image'])).convert('RGB')
        scale=min(1760/shot.width,720/shot.height);shot=shot.resize((round(shot.width*scale),round(shot.height*scale)),Image.Resampling.LANCZOS)
        im.paste(shot,((W-shot.width)//2,245+(720-shot.height)//2))
        fitted(d,80,978,s.get('note',''),1760,23,TEAL)
    elif k=='results':
        rows=[['計測範囲','Full replay','Ultraverse','高速化率'],['リプレイのみ','459.107 s','0.174 s','2,639×'],['結果生成まで','483.78 s','1.26 s','384×'],['＋チェックポイント読込','533.63 s','58.80 s','9.1×']] if ja else [['Timing boundary','Full replay','Ultraverse','Speedup'],['Replay only','459.107 s','0.174 s','2,639×'],['Through results','483.78 s','1.26 s','384×'],['+ Checkpoint load','533.63 s','58.80 s','9.1×']]
        rows=s.get('result_rows',rows)
        cols=[100,760,1160,1570]
        for i,row in enumerate(rows):
            y=300+135*i;box(d,(80,y,1840,y+112),CARD)
            for j,val in enumerate(row):fitted(d,cols[j],y+30,val,610 if j==0 else 350 if j<3 else 240,33 if i==0 else 37,MUTED if i==0 else TEAL if j>=2 else WHITE,i>0)
        text(d,100,890,'事前解析・初期DB構築を除く。画面で変更された4行を照合。' if ja else 'Excludes pre-analysis and initial DB creation. Four displayed changes matched.',28,MUTED)
        text(d,100,947,'各方式1回の測定。DB全体の一致を独立検証したものではない。' if ja else 'One run per mode. Whole-database equality was not independently verified.',25,MUTED)
    elif k=='end':
        for j,line in enumerate(s['body']):fitted(d,100,335+j*140,line,1720,40,TEAL if j<2 else MUTED,j<2)
        text(d,100,820,'Original implementation: gogo9th/ultraverse-sigmod',30)
        text(d,100,880,'https://github.com/gogo9th/ultraverse-sigmod',28,BLUE)
        text(d,100,940,'Ko et al. • Ultraverse • https://arxiv.org/abs/2211.05327',24,MUTED)
    return im

def duration(f):return float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',str(f)]))
def stamp(s):
    ms=round(s*1000);return f'{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}'
async def speak(scene,lang,out):
    voice='ja-JP-NanamiNeural' if lang=='ja' else 'en-US-AriaNeural'
    key=hashlib.sha256((scene['tts']+voice+'+0%').encode()).hexdigest()[:16]
    f=out/f"{scene['id']}_{key}.mp3";bf=f.with_suffix('.json')
    if not f.exists() or not bf.exists():
        bounds=[];temp=f.with_suffix('.tmp')
        communicate=edge_tts.Communicate(scene['tts'],voice,rate='+0%')
        with temp.open('wb') as dest:
            async for chunk in communicate.stream():
                if chunk['type']=='audio':dest.write(chunk['data'])
                elif chunk['type']=='SentenceBoundary':bounds.append({k:chunk[k] for k in ['offset','duration','text']})
        if temp.stat().st_size<1000:raise RuntimeError('Empty synthesized audio')
        temp.replace(f);bf.write_text(json.dumps(bounds,ensure_ascii=False))
    return f,duration(f),json.loads(bf.read_text())
async def build(lang,frames_only=False,only_scene=None):
    scenes=json.loads((P/f'storyboard/{lang}.json').read_text());out=P/'build'/lang;out.mkdir(parents=True,exist_ok=True)
    if frames_only:
        for s in scenes:render(s,lang,s.get('images',[None])[0]).save(out/f"preview_{s['id']}.png")
        return
    cert=os.getenv('CODEX_PROXY_CERT')
    if cert:
        import edge_tts.communicate as communicator
        communicator.SSL_CTX.load_verify_locations(cert)
    sem=asyncio.Semaphore(3)
    async def worker(s):
        async with sem:
            result=await speak(s,lang,out);print(f"{lang} audio {s['id']} ready",flush=True);return result
    voices=await asyncio.gather(*(worker(s) for s in scenes))
    offset=0;subtitles=[];chapters=[];clips=[]
    for s,(voice,t,bounds) in zip(scenes,voices):
        seconds=math.ceil((t+1.0)*24)/24
        chapters.append({'start_s':offset,'duration_s':seconds,'title':s['title']})
        for bi,b in enumerate(bounds):
            start=offset+b['offset']/1e7;end=offset+(b['offset']+b['duration'])/1e7
            if bi+1<len(bounds):end=min(end,offset+bounds[bi+1]['offset']/1e7-.001)
            subtitles.append(f"{len(subtitles)+1}\n{stamp(start)} --> {stamp(end)}\n{b['text']}\n")
        clip=out/f"clip_{s['id']}.mp4";clips.append(clip)
        if only_scene is None or s['id']==only_scene or not clip.exists():
            files=s.get('images',[s.get('image')]);frames=[]
            for j,img in enumerate(files):
                f=out/f"scene_{s['id']}_{j:02}.png";render(s,lang,img).save(f);frames.append(f)
            seq=out/f"seq_{s['id']}.txt";seq.write_text(''.join(f"file '{f}'\nduration {seconds/len(frames):.8f}\n" for f in frames)+f"file '{frames[-1]}'\n")
            subprocess.run(['ffmpeg','-y','-v','error','-f','concat','-safe','0','-i',str(seq),'-i',str(voice),'-af','apad','-t',str(seconds),'-vf',f'fps=24,tpad=stop_mode=clone:stop_duration={seconds}','-fps_mode','cfr','-c:v','libx264','-threads','4','-preset','veryfast','-crf','21','-pix_fmt','yuv420p','-c:a','aac','-b:a','128k',str(clip)],check=True)
        offset+=seconds;print(f"{lang} rendered {s['id']}/{len(scenes)} ({seconds:.1f}s)",flush=True)
    join=out/'join.txt';join.write_text(''.join(f"file '{f}'\n" for f in clips))
    target=P/f'media/Ultraverse_Demo_{lang.upper()}.mp4'
    srt=P/f'media/Ultraverse_Demo_{lang.upper()}.srt';srt.write_text('\n'.join(subtitles))
    subprocess.run(['ffmpeg','-y','-v','error','-f','concat','-safe','0','-i',str(join),'-i',str(srt),'-map','0:v','-map','0:a','-map','1:0','-c:v','copy','-c:a','copy','-c:s','mov_text','-metadata:s:s:0','language='+('jpn' if lang=='ja' else 'eng'),'-movflags','+faststart',str(target)],check=True)
    (P/f'media/chapters_{lang}.json').write_text(json.dumps(chapters,ensure_ascii=False,indent=2))
    print(f'FINISHED {target.name} {duration(target):.2f}s {target.stat().st_size} bytes',flush=True)
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--lang',choices=['ja','en','all'],default='all');ap.add_argument('--frames-only',action='store_true');ap.add_argument('--only-scene',help='Rebuild one scene while reusing other existing clips');args=ap.parse_args()
    for lang in ['ja','en'] if args.lang=='all' else [args.lang]:asyncio.run(build(lang,args.frames_only,args.only_scene))
