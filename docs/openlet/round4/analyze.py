from pathlib import Path
import csv,json,numpy as np
from collections import defaultdict
root=Path(__file__).resolve().parent
output=[]
for f in sorted(root.glob("*/average.json")):
    r=json.loads(f.read_text())["rounds"][0]
    seed=r["seed"]
    rows=defaultdict(list)
    with (f.parent/f"mon_{seed}.csv").open() as file:
        for a in csv.reader(file):
            if len(a)<6: continue
            k=a[1]
            if k=="cmd_vel" and any(map(float,a[2:6])): rows[k].append(float(a[0]))
            if k.startswith(("state_","cam_")):rows[k].append((float(a[0]),float(a[2])))
            if k in ("box1","box2"):rows[k].append([float(a[0]),*map(float,a[2:5])])
    t=np.sort(rows["cmd_vel"])
    assert len(t)==650,len(t)
    d=dict(model=r["model_name"][:-2],seed=seed,score=r["score"],**r["score_values"]["components"],cmd_Hz=649/(t[-1]-t[0]))
    for k in ("cam_h","cam_l","cam_r"):
        c=np.array(sorted(rows[k]))
        idx=c[:,0].searchsorted(t)-1
        assert min(idx)>=0
        d[k+"_Hz"]=(idx[-1]-idx[0])/(t[-1]-t[0])
        if k=="cam_h":
            d["age50_s"],d["age95_s"]=np.percentile(t-c[idx,1],[50,95])
    for i in "12":
        k="box"+i
        b=np.array(rows[k])
        q=b[(b[:,0]>=t[0])&(b[:,0]<=t[-1]),1:]
        delta=(q-q[0])*1000
        d[k+"_z_mm"]=max(delta[:,2])
        d[k+"_xy_mm"]=max(np.linalg.norm(delta[:,:2],axis=1))
        for key,name in [("state_held"+i,"contact"),("state_box_"+i,"lift")]:
            a=None; spans=[]
            for ts,val in sorted(rows[key])+[(t[-1],0)]:
                if ts>t[-1]:break
                if int(val)&1:
                    if a is None:a=max(ts,t[0])
                elif a is not None:
                    if ts>a:spans.append(ts-a)
                    a=None
            events=[ts for ts,val in sorted(rows[key]) if t[0]<=ts<=t[-1] and int(val)&1]
            d[k+"_"+name+"_first_step"]=int(t.searchsorted(events[0])) if events else None
            if name=="contact":
                ends=[ts for ts,val in sorted(rows[key]) if t[0]<=ts<=t[-1] and val==0]
                last=ends[-1] if events and ends and ends[-1]>=events[-1] else None
                d[k+"_last_release_step"]=int(t.searchsorted(last)) if last else None
            else:
                d[k+"_first_lift_minus_last_release_s"]=events[0]-last if events and last else None
            d[k+"_"+name+"_max_s"]=max(spans,default=0)
            d[k+"_"+name+"_sum_s"]=sum(spans)
    output.append({k:round(float(v),4) if isinstance(v,(float,np.floating)) else v for k,v in d.items()})
    print(output[-1])
if output:
    with (root/"metrics.csv").open("w",newline="") as out:
        w=csv.DictWriter(out,fieldnames=output[0]);w.writeheader();w.writerows(output)

