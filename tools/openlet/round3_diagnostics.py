"""Recompute Task 2 diagnostics from round 3 ROS monitor logs. Requires NumPy."""
import csv
import json
from pathlib import Path
import numpy as np

import sys
root = Path(sys.argv[1]).resolve() if len(sys.argv)>1 else Path.cwd()
folder = root / 'results' / 'round3'
records = []
for score in sorted(folder.glob('C*/average.json')):
    group = score.parent.name
    rounds = json.loads(score.read_text(encoding='utf8'))['rounds']
    path = root / 'raw_round3' / ('mon_' + group + '.csv')
    traces = {}
    if path.exists():
        commands, cameras, boxes = [], [], [[], []]
        for line in path.open():
            if ',box' in line:
                t, name, x, y, z, *_ = line.split(',')
                boxes[int(name[-1])-1].append([float(i) for i in (t,x,y,z)])
            elif ',cmd_vel,' in line:
                r = line.split(',')
                if any(map(float,r[2:6])):
                    commands.append(float(r[0]))
            elif ',cam_h,' in line:
                t, _, stamp, *_ = line.split(',')
                cameras.append((float(t),float(stamp)))
        cam = np.array(sorted(cameras))
        boxes = list(map(np.array,boxes))
        windows = np.sort(commands).reshape(-1,650)
        # C4 monitoring started at seed 30.
        assert len(windows) == (3 if group.startswith('C4') else 5)
        for r,t in zip(rounds[-len(windows):],windows):
            assert np.diff(t).max()<12
            data = traces[r['seed']] = {}
            idx = cam[:,0].searchsorted(t)-1
            assert idx.min()>=0
            data['median_cmd_minus_latest_stamp_s'] = round(np.median(t-cam[idx,1]),3)
            step = 100 if group.startswith('C2') else 8
            data['frames_at_chunk_starts_proxy'] = len(set(idx[::step]))
            for n,b in enumerate(boxes,1):
                q = b[(b[:,0]>=t[0]) & (b[:,0]<=t[-1]),1:]
                delta = (q-q[0])*1000
                data[f'box{n}_peak_z_rise_mm'] = round(delta[:,2].max(),3)
                data[f'box{n}_max_xy_shift_mm'] = round(np.linalg.norm(delta[:,:2],axis=1).max(),3)
    for r in rounds:
        records.append(dict(group=group,seed=r['seed'],score=r['score'],**r['score_values']['components'],**traces.get(r['seed'],{})))
with (folder/'round3_diagnostics.csv').open('w',newline='',encoding='utf-8-sig') as out:
    writer = csv.DictWriter(out,fieldnames=list(dict.fromkeys(k for r in records for k in r)))
    writer.writeheader()
    writer.writerows(records)

