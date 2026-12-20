"""Generate static bilingual playback pages and browser-compatible captions."""
import html,json,re
from pathlib import Path
P=Path(__file__).resolve().parents[1]
base='https://onizukalab.github.io/Ultraverse-demo/'
style='''*{box-sizing:border-box}body{margin:0;background:#0b1324;color:#eff5fc;font:17px/1.6 system-ui,sans-serif}main{max-width:1120px;margin:auto;padding:36px 24px 60px}a{color:#64e3cb;text-underline-offset:4px}a:focus-visible,button:focus-visible{outline:3px solid #fff;outline-offset:5px}header{display:flex;justify-content:space-between;gap:20px;align-items:center;flex-wrap:wrap}header a{text-decoration:none}nav{display:flex;gap:20px}.brand{font-weight:750;letter-spacing:.12em;color:#64e3cb}h1{font-size:clamp(30px,5vw,48px);line-height:1.2;margin-bottom:12px}.muted{color:#aec0d8}video{width:100%;aspect-ratio:16/9;background:#000;display:block;border-radius:12px}.player{margin-top:28px}.actions{display:flex;gap:14px;flex-wrap:wrap;margin:18px 0}button,.button{font:inherit;border:1px solid #47627f;border-radius:8px;background:#15263c;color:#eff5fc;padding:10px 18px;text-decoration:none;cursor:pointer}button:hover,.button:hover{background:#23405a}button.primary{background:#57dfc1;color:#0b1324;border-color:#57dfc1;font-weight:700}details{border-top:1px solid #34465d;margin-top:28px;padding-top:18px}summary{cursor:pointer;font-weight:650}.chapters{display:grid;grid-template-columns:1fr 1fr;gap:8px;padding:0;list-style:none}.chapters button{display:flex;text-align:left;width:100%;gap:14px;font-size:15px}.chapters time{color:#64e3cb;font-variant-numeric:tabular-nums;white-space:nowrap}.cards{display:grid;grid-template-columns:1fr 1fr;gap:24px;margin:38px 0}.card{padding:30px;border:1px solid #34465d;border-radius:14px;background:#15243a}.card h2{margin-top:0}.card .button{display:inline-block}footer{margin-top:42px;border-top:1px solid #34465d;padding-top:20px;font-size:14px;color:#aec0d8}@media(max-width:650px){main{padding:24px 16px}.chapters,.cards{grid-template-columns:1fr}}'''
(P/'player.css').write_text(style)
(P/'player.js').write_text('''const video = document.querySelector('video');
const playButton = document.querySelector('#play');
const status = document.querySelector('#status');
const ja = document.documentElement.lang === 'ja';
async function play() {
  try { await video.play(); status.textContent = ''; }
  catch { status.textContent = ja ? '動画下部の再生ボタンを押してください。' : 'Please use the play control below the video.'; }
}
playButton.addEventListener('click', () => video.paused ? play() : video.pause());
video.addEventListener('play', () => {playButton.textContent = ja ? '一時停止' : 'Pause';});
video.addEventListener('pause', () => {playButton.textContent = ja ? '再生する' : 'Play video';});
video.addEventListener('ended', () => {playButton.textContent = ja ? 'もう一度再生' : 'Replay';});
video.addEventListener('error', () => {status.textContent = ja ? '動画を読み込めませんでした。MP4のリンクをお試しください。' : 'The video could not be loaded. Please try the MP4 link.';});
document.querySelectorAll('[data-start]').forEach(button => button.addEventListener('click', () => {
  video.currentTime = Number(button.dataset.start);
  play();
}));
''')
def shell(lang,title,body):
 return f'''<!doctype html>
<html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="description" content="Ultraverse: repair the past and recompute the present. English and Japanese narrated demonstrations."><title>{html.escape(title)} | Ultraverse</title><link rel="stylesheet" href="player.css"></head><body><main><header><a class="brand" href="index.html">ULTRAVERSE</a><nav aria-label="Language"><a href="ja.html" lang="ja">日本語</a><a href="en.html" lang="en">English</a><a href="https://github.com/OnizukaLab/Ultraverse-demo">GitHub</a></nav></header>{body}<footer>Onizuka Lab · <a href="https://dl.acm.org/doi/10.1145/3709734">ACM paper</a> · <a href="https://github.com/gogo9th/ultraverse-sigmod">Original implementation</a></footer></main></body></html>'''
durations={}
for lang in ['ja','en']:
 ja=lang=='ja';upper=lang.upper();chapters=json.loads((P/f'media/chapters_{lang}.json').read_text())
 srt=(P/f'media/Ultraverse_Demo_{upper}.srt').read_text()
 vtt='WEBVTT\n\n'+re.sub(r'(\d\d:\d\d:\d\d),(\d{3})',r'\1.\2',srt)
 (P/f'media/Ultraverse_Demo_{upper}.vtt').write_text(vtt)
 asset_version='' if ja else '?v=20261220-en-ui'
 title='過去を修復し、新しい現在へ' if ja else 'Repair the past. Recompute the present.'
 seconds=round(sum(c['duration_s'] for c in chapters))
 durations[lang]=f'{seconds//60}分{seconds%60:02}秒' if ja else f'{seconds//60} minutes {seconds%60:02} seconds'
 desc=f'日本語ナレーション · {durations[lang]} · 字幕付き' if ja else f'English narration · {durations[lang]} · Captions available'
 note='再生ボタンを押すと、このページで視聴できます。字幕・音量・全画面は動画のコントロールから変更できます。' if ja else 'Press play to watch here. Use the video controls for captions, volume, seeking, and full screen.'
 lis=''.join(f'<li><button type="button" data-start="{c["start_s"]:.3f}"><time>{int(c["start_s"])//60:02}:{int(c["start_s"])%60:02}</time><span>{html.escape(c["title"])}</span></button></li>' for c in chapters)
 body=f'''<h1>{title}</h1><p class="muted">{desc}</p><section class="player" aria-label="{'動画プレーヤー' if ja else 'Video player'}"><video id="demo-video" controls playsinline preload="metadata" aria-label="Ultraverse {'日本語版' if ja else 'English demo'}"><source src="media/Ultraverse_Demo_{upper}.mp4{asset_version}" type="video/mp4"><track kind="subtitles" src="media/Ultraverse_Demo_{upper}.vtt{asset_version}" srclang="{lang}" label="{'日本語' if ja else 'English'}">{'お使いのブラウザでは動画を再生できません。' if ja else 'Your browser does not support video playback.'}</video><div class="actions"><button class="primary" id="play" type="button">{'再生する' if ja else 'Play video'}</button><a class="button" href="media/Ultraverse_Demo_{upper}.mp4{asset_version}" download>{'MP4をダウンロード' if ja else 'Download MP4'}</a></div><p id="status" role="status"></p><p class="muted">{note}</p></section><details><summary>{'チャプターから再生' if ja else 'Jump to a chapter'}</summary><ol class="chapters">{lis}</ol></details><p class="muted">{'操作画面は2026年12月9日の記録です。待ち時間を短縮して編集しています。' if ja else 'Application screens were re-recorded in English on December 20, 2026. Narration, captions, and diagrams are also in English; waiting time is shortened.'}</p><script src="player.js" defer></script>'''
 (P/f'{lang}.html').write_text(shell(lang,title,body))
body='''<h1>Repair the past.<br>Recompute the present.</h1><p class="muted">Ultraverse · Retroactive database repair and what-if analysis<br><span lang="ja">過去へ戻る → DB修復 → 新しい現在へ</span></p><div class="cards"><section class="card" lang="ja"><h2>日本語版</h2><p>原理と依存関係の図解、米価格・クーポンの修復デモ。</p><p class="muted">8分54秒 · 日本語ナレーション・字幕</p><a class="button" href="ja.html">日本語版を再生 →</a></section><section class="card" lang="en"><h2>English</h2><p>Principles, dependency diagrams, and recorded retail repair demonstrations.</p><p class="muted">8 minutes · English narration and captions</p><a class="button" href="en.html">Watch in English →</a></section></div>'''
body=body.replace('8分54秒',durations['ja']).replace('8 minutes',durations['en'])
(P/'index.html').write_text(shell('en','Watch the demo',body));(P/'.nojekyll').touch()
p=P/'README.md';s=p.read_text()
s=s.replace('| English | [Ultraverse_Demo_EN.mp4](media/Ultraverse_Demo_EN.mp4)',f'| English | [▶ Watch in English]({base}en.html)')
s=s.replace('| Japanese | [Ultraverse_Demo_JA.mp4](media/Ultraverse_Demo_JA.mp4)',f'| Japanese | [▶ 日本語版を再生]({base}ja.html)')
if '[Open the video player / 動画再生ページ]' not in s:s=s.replace('## Watch\n','## Watch\n\n[Open the video player / 動画再生ページ]('+base+') — watch directly in your browser, with playback controls, captions, and chapter navigation.\n')
s=s.replace('Download the MP4 if your GitHub preview cannot play it.','The playback pages provide native browser controls and WebVTT captions. MP4 downloads are also available from each player.')
s=s.replace('- `media/`: final videos, SRT captions, and chapter timing JSON.','- `media/`: final videos, SRT/WebVTT captions, and chapter timing JSON.\n- `index.html`, `ja.html`, `en.html`, `player.css`, `player.js`: GitHub Pages playback site.\n- `scripts/build_pages.py`: regenerate playback pages and WebVTT captions after editing videos (run after `scripts/build.py`).')
s=re.sub(r'Duration: .*?\n',f"Duration: **{durations['en']} (English)** and **{durations['ja']} (Japanese)**. Both editions keep the technical introduction and focus the demonstrations on operations and outcomes.\n",s)
s=s.replace(durations['ja']+' (Japanese)',durations['ja'].replace('分',' minutes ').replace('秒',' seconds')+' (Japanese)')
p.write_text(s)
print('Created bilingual players, chapter buttons, WebVTT captions, and README links.')
