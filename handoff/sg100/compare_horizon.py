import argparse
import time
from pathlib import Path
import numpy as np
import torch
torch.multiprocessing.set_sharing_strategy('file_system')
from lerobot.datasets.lerobot_dataset import LeRobotDataset
from lerobot.configs.policies import PreTrainedConfig
from lerobot.policies.factory import get_policy_class, make_pre_post_processors

parser = argparse.ArgumentParser(description="Compare ACT action refresh intervals on ten held-out episodes.")
parser.add_argument("dataset", type=Path)
parser.add_argument("checkpoint", type=Path, help="Original pretrained_model directory")
parser.add_argument("--output", type=Path, default=Path("horizon-errors.npz"))
parser.add_argument("--device", default="cpu")
args = parser.parse_args()
EPS = list(range(450, 500, 5))
ds = LeRobotDataset("local/task2_box_move", root=args.dataset.resolve(), episodes=EPS, video_backend="pyav")
names = ds.meta.features["action"]["names"]["action_names"]
std = np.array(ds.meta.stats["action"]["std"], dtype=np.float64)
std[std < 1e-6] = 1.0
groups = {
    "左臂": [i for i, n in enumerate(names) if n.startswith("zarm_l")],
    "左手": [i for i, n in enumerate(names) if n.startswith("left_sg100")],
    "右臂": [i for i, n in enumerate(names) if n.startswith("zarm_r")],
    "右手": [i for i, n in enumerate(names) if n.startswith("right_sg100")],
    "底盘": [i for i, n in enumerate(names) if n in ("vx", "vy", "vyaw")],
}


path=str(args.checkpoint.resolve())
cfg=PreTrainedConfig.from_pretrained(path)
cfg.device=args.device
pol=get_policy_class(cfg.type).from_pretrained(path,config=cfg).to(args.device).eval()
pre,post=make_pre_post_processors(cfg,pretrained_path=path, preprocessor_overrides={"device_processor": {"device": args.device}})
loader=torch.utils.data.DataLoader(ds,batch_size=None,shuffle=False,num_workers=5,prefetch_factor=3)
horizons=[100,50,20,10]
tracks={k:[] for k in horizons}
cur=None
t=time.time()
with torch.inference_mode():
    for s in loader:
        ep=int(s['episode_index'])
        if ep!=cur:
            pol.reset()
            cur=ep
            step=0
            for k in horizons: tracks[k].append([])
        if step%10==0:
            obs={k:v for k,v in s.items() if k.startswith('observation.')}
            obs['task']=s['task']
            chunk=pol.predict_action_chunk(pre(obs))[0]
            assert chunk.shape==(100,39)
            if step==0: saved={}
            for k in horizons:
                if step%k==0: saved[k]=chunk
        a=post(torch.stack([saved[k][step%k] for k in horizons])).cpu().numpy()
        for k,err in zip(horizons,a-s['action'].numpy(),strict=True):
            tracks[k][-1].append(err)
        step+=1
        if step==1: print('episode',ep,'elapsed',time.time()-t,flush=True)
for k,v in tracks.items():
    e=np.concatenate(v)
    print(k,'norm_mae',round(float((abs(e)/std).mean()),5),'base_mae',abs(e[:,-3:]).mean(0),'arm_mae',abs(e[:,groups['左臂']+groups['右臂']]).mean(),'hand_mae',abs(e[:,groups['左手']+groups['右手']]).mean(),'base_velocity_integral_error',np.mean([abs(np.array(q)[:,-3:].sum(0)*.1) for q in v],axis=0))
np.savez_compressed(args.output,**{str(k):np.concatenate(v) for k,v in tracks.items()},lengths=[len(x) for x in tracks[100]],eps=EPS)
