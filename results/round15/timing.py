"""Estimate camera age via the independent JPEG observer and read ACT loop timing."""
import csv,re,sys,bisect,statistics as stats,datetime as dt
from pathlib import Path

def wall(s):
    return dt.datetime.strptime(s,'%Y-%m-%d %H:%M:%S,%f').replace(tzinfo=dt.timezone(dt.timedelta(hours=8))).timestamp()

def timing(p):
    txt=(p/'eval.log').read_text(errors='replace')
    act=[list(map(float,x.split())) for x in re.findall(r'Step \d+: Executing action \[([^\]]+)\]',txt)]
    states=[list(map(float,x.split())) for x in re.findall(r'concated value: \[([^\]]+)\]',txt)]
    stamps=[wall(s) for s in re.findall(r'(20[0-9-]+ [0-9:,]+) - .*STATE: contained',txt)]
    # reset() takes 10 samples for averaging, then 1 return observation. Each step returns 1.
    assert len(states)==len(stamps)==len(act)+11
    assert all(len(x)==36 for x in states) and all(len(x)==39 for x in act)
    states=states[10:]; stamps=stamps[10:-1]
    with (p/'frames/frames_index.csv').open() as f: rows=list(csv.DictReader(f))
    out={'tag':p.name}
    for cam in ('cam_h','cam_l','cam_r'):
        frames=sorted((float(x['t_recv']),float(x['hdr_stamp'])) for x in rows if x['cam']==cam)
        times=[x[0] for x in frames]
        ages=[1000*(t-frames[bisect.bisect_right(times,t)-1][1]) for t in stamps if times[0]<t<times[-1]]
        out[cam+'_matched']=len(ages)
        if ages:
            out[cam+'_p50_ms']=round(stats.median(ages),1)
            out[cam+'_p95_ms']=round(sorted(ages)[int(.95*len(ages))],1)
    for j in (3,21):
        for k in range(5):
            out['elbow%d_lag%d_rad'%(j,k)]=round(stats.mean(abs(act[i][j]-states[i+k][j]) for i in range(38,70)),4)
    inf=[(int(i),float(t)) for i,t in re.findall(r'step (\d+), action infer time: ([0-9.]+)s',txt)]
    out.update(first_infer_s=inf[0][1],refill_median_s=stats.median(t for i,t in inf if i and i%100==0),other_median_s=stats.median(t for i,t in inf if i%100))
    return out

if __name__=='__main__':
    data=list(map(timing,map(Path,sys.argv[1:])))
    w=csv.DictWriter(sys.stdout,list(data[0].keys()))
    w.writeheader()
    w.writerows(data)
