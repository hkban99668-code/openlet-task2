"""Audit only training episodes. No media or source parquet is rewritten."""
import argparse, csv, json, random, copy, yaml
from pathlib import Path
import numpy as np
import pyarrow.parquet as pq

def audit(root,out,exclude=None):
    base=json.loads(Path(__file__).with_name("original.json").read_text())
    ids=base["dataset"]["episodes"]
    info=json.loads((root/"meta/info.json").read_text())
    if ids!=list(range(450)) or info["fps"]!=10 or info["total_episodes"]!=500:
        raise ValueError("Expected Task2 10 Hz, 450 train + 50 holdout")
    out.mkdir(parents=True,exist_ok=False)
    columns=["episode_index","frame_index","timestamp","observation.state","action"]
    rows={i:[] for i in ids}
    for f in sorted((root/"data").rglob("*.parquet")):
        for b in pq.ParquetFile(f).iter_batches(columns=columns,batch_size=4096):
            for r in b.to_pylist():
                i=r["episode_index"]
                if i in rows: rows[i].append(r)
    if any(not v for v in rows.values()): raise ValueError("Missing training episodes, check dataset")
    bad=set()
    review={}
    if exclude:
        review=json.loads(exclude.read_text())
        if not all(str(k).isdigit() and int(k) in rows and str(v).strip() for k,v in review.items()):
            raise ValueError("Reviewed exclusions require train IDs and reasons")
    with (out/"audit.csv").open("w",newline="") as f:
        w=csv.writer(f)
        w.writerow(["episode","frames","excluded_reason","max_dt_error_s","max_arm_action_jump_rad","max_base_speed","longest_identical_state_action_run_frames"])
        for i,seq in rows.items():
            seq.sort(key=lambda r:r["frame_index"])
            t=np.asarray([r["timestamp"] for r in seq],float)
            s=np.asarray([r["observation.state"] for r in seq],float)
            a=np.asarray([r["action"] for r in seq],float)
            n=len(seq)
            if s.shape!=(n,36) or a.shape!=(n,39): raise ValueError(f"Wrong features at {i}")
            reasons=[]
            if not np.isfinite(t).all() or not np.isfinite(s).all() or not np.isfinite(a).all(): reasons.append("nonfinite")
            if [r["frame_index"] for r in seq]!=list(range(n)): reasons.append("frame_index")
            if np.any(np.diff(t)<=0): reasons.append("nonmonotonic")
            if str(i) in review: reasons.append(review[str(i)])
            if reasons: bad.add(i)
            changes=np.where(np.any(np.diff(np.c_[s,a],axis=0)!=0,axis=1))[0]+1
            jump=np.abs(np.diff(a[:,np.r_[0:7,18:25]],axis=0)).max(initial=0)
            w.writerow([i,n,"|".join(reasons),np.abs(np.diff(t)-.1).max(initial=0),jump,np.linalg.norm(a[:,-3:-1],axis=1).max(),np.diff(np.r_[0,changes,n]).max()])
    print(f"Training episodes excluded: {len(bad)}/450")
    if not bad:
        print("No contrast. Review audit.csv and video before making reasoned exclusions.")
        return
    if len(bad)==len(ids): raise ValueError("All episodes excluded, inspect data format")
    kept=sorted(set(ids)-bad)
    groups={"A_original":ids,"B_clean":kept,"C_random":sorted(random.Random(1000).sample(ids,len(kept)))}
    for name,subset in groups.items():
        cfg=copy.deepcopy(base)
        cfg["dataset"].update(root=str(root.resolve()),episodes=subset)
        cfg.update(steps=60000,save_freq=20000,job_name=name,output_dir=str(out.resolve()/"runs"/name),resume=False)
        cfg["policy"]["pretrained_path"]=None
        target=out/name/"total"
        target.mkdir(parents=True)
        (target/"act_total.yaml").write_text(yaml.safe_dump(cfg,sort_keys=False))
    (out/"groups.json").write_text(json.dumps(groups))

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("root",type=Path)
    p.add_argument("out",type=Path)
    p.add_argument("--exclude",type=Path)
    a=p.parse_args()
    audit(a.root,a.out,a.exclude)

