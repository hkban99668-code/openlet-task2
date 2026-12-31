"""Offline join of same-box bimanual contact transitions and bottom-centre height."""
import bisect,csv,sys,statistics,json,math
from pathlib import Path

def read(path):
    with path.open() as f:
        yield from csv.DictReader(f)

def analyze(p):
    obs=p/'obs'
    metric=json.loads((p/'metrics.json').read_text())
    times=[float(r['t_wall']) for r in read(obs/'hand_cmd.csv')]
    assert metric['steps']==len(times) and times==sorted(times)
    def step(t):
        return max(0,min(len(times)-1,bisect.bisect_right(times,t)-1))
    start=times[0]
    end=times[-1]+1
    poses={1:[],2:[]}
    flags={1:[],2:[]}
    for r in read(obs/'boxes.csv'):
        i=int(r['topic'].split('box_')[1][0])
        t=float(r['t_wall'])
        if start<=t<=end:poses[i].append((t,float(r['t_sim']),float(r['pz'])))
    for r in read(obs/'flags.csv'):
        if r['kind'] in ('held1','held2'):
            flags[int(r['kind'][-1])].append((float(r['t_wall']),int(r['value'])))
    for i in (1,2):
        series=sorted(poses[i]); changes=sorted(flags[i])
        events=[t for t,v in changes]
        def contact(t):
            n=bisect.bisect_right(events,t)
            return changes[n-1][1] if n else None
        if len(series)<8 or contact(start) is None:
            yield [p.name,i,'NA','NA','NA','NA','NA','NA','NA','missing','NA']
            continue
        z0=statistics.median(x[2] for x in series[:8])
        peak=max(series,key=lambda x:x[2])
        gaps=int(series[0][0]-start>.25 or end-series[-1][0]>.25)
        pauses=0
        best=(0.,None,None)
        beginning=None
        for (w0,t0,z1),(w1,t1,z2) in zip(series,series[1:]):
            if w1-w0>.25:pauses+=1
            if t1<t0 or t1-t0>.10 or w1<=w0:
                gaps+=1;beginning=None
                continue
            threshold=z0+.005
            knots=[w0,*events[bisect.bisect_right(events,w0):bisect.bisect_left(events,w1)],w1]
            if (z1-threshold)*(z2-threshold)<0:
                knots.append(w0+(threshold-z1)/(z2-z1)*(w1-w0))
                knots.sort()
            def sim(w):return t0+(w-w0)*(t1-t0)/(w1-w0)
            for a,b in zip(knots,knots[1:]):
                mid=(a+b)/2
                if not contact(mid) or z1+(mid-w0)/(w1-w0)*(z2-z1)<threshold:
                    beginning=None;continue
                if beginning is None:beginning=(a,sim(a))
                seconds=sim(b)-beginning[1]
                if seconds>best[0]:best=(seconds,step(beginning[0]),step(b-1e-6))
        seconds,first,last=best
        ok='yes' if seconds>=.5 else ('partial' if gaps else 'no')
        yield [p.name,i,round(seconds,5),first,last,ok,round((peak[2]-z0)*1000,2),step(peak[0]),contact(peak[0]),gaps,pauses]

if __name__=='__main__':
    out=csv.writer(sys.stdout,lineterminator='\n')
    out.writerow(['tag','box','joint_lift_s','start_step','end_step','sustained_0_5s','peak_dz_mm','peak_step','contact_at_peak','sim_gaps','wall_pauses'])
    for p in map(Path,sys.argv[1:]):
        out.writerows(analyze(p))
