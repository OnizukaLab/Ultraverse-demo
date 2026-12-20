"""Apply the fresh English UI recording and its measured results to the concise edit."""
import json
from pathlib import Path
P=Path(__file__).resolve().parents[1]
def update(scenes):
    m=json.loads((P/'evidence/measurements_en_20261220.json').read_text())
    root='en_20261220/'
    for s in scenes:
        s['capture_date']='2026-12-20'
        if s['kind'].startswith('screen'):
            s['note']='Recorded English UI | December 20, 2026 | Waiting time edited'
    scenes[5]['image']=root+'s1_setup.png'
    s=scenes[6];s['images']=[root+x for x in ['s1_ready.png','s1_run.png','s1_result.png']]
    s['sub']=f"{m['s1']['replay_s']:.3f} seconds | 4,823 transactions replayed"
    s['voice']=f"Start replay. This run processed 4,823 transactions in {m['s1']['replay_s']:.3f} seconds, changing 76 rows across six tables. Loading time is excluded. Waiting has been shortened in this video."
    scenes[8]['image']=root+'s3_setup.png'
    s=scenes[9];s['images']=[root+'s3_ready.png',root+'s3_result.png']
    u=m['s3_ultraverse'];f=m['s3_full']
    s['sub']=f"Replay: {u['replay_s']:.3f} s | Replay start to results: {u['wall_s']:.2f} s"
    s['voice']=f"Ultraverse replays only 68 transactions. Replay takes {u['replay_s']:.3f} seconds, or {u['wall_s']:.2f} seconds through result generation, excluding checkpoint loading."
    scenes[10]['image']=root+'s3_detail.png'
    s=scenes[11];s['sub']='Scenario 3 | Recorded December 20, 2026 | One run per mode'
    replay=f['replay_s']/u['replay_s'];wall=f['wall_s']/u['wall_s'];combined=(f['wall_s']+f['checkpoint_s'])/(u['wall_s']+u['checkpoint_s'])
    s['result_rows']=[['Timing boundary','Full replay','Ultraverse','Speedup'],['Replay only',f"{f['replay_s']:.3f} s",f"{u['replay_s']:.3f} s",f'{replay:,.0f}×'],['Through results',f"{f['wall_s']:.2f} s",f"{u['wall_s']:.2f} s",f'{wall:,.0f}×'],['+ Checkpoint load',f"{f['wall_s']+f['checkpoint_s']:.2f} s",f"{u['wall_s']+u['checkpoint_s']:.2f} s",f'{combined:.1f}×']]
    s['voice']=f"Full replay produces the same four displayed changes. Through result generation, this recorded comparison shows about a {wall:.0f}-fold speedup. Including checkpoint loading, it is {combined:.1f}-fold. Pre-analysis and initial database creation are excluded; whole-database equality was not independently verified."
    return scenes
