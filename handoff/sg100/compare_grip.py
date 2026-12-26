import argparse
from pathlib import Path
import torch
from lerobot.datasets.lerobot_dataset import LeRobotDataset
from lerobot.configs.policies import PreTrainedConfig
from lerobot.policies.factory import get_policy_class, make_pre_post_processors
from sg100_rad import FINGERS
torch.multiprocessing.set_sharing_strategy("file_system")
parser = argparse.ArgumentParser(description="Compare SG100 units using recorded observations.")
parser.add_argument("dataset", type=Path)
parser.add_argument("original", type=Path)
parser.add_argument("converted", type=Path)
parser.add_argument("--device", default="cpu")
args = parser.parse_args()
d=LeRobotDataset("local/task2_box_move",root=args.dataset.resolve(),episodes=list(range(450,500)),video_backend='pyav')
samples=torch.utils.data.Subset(d,range(0,len(d),25))
loader=torch.utils.data.DataLoader(samples,batch_size=8,num_workers=4,prefetch_factor=2)
src=args.original.resolve()
cfg=PreTrainedConfig.from_pretrained(src)
cfg.device=args.device
pol=get_policy_class('act').from_pretrained(src,config=cfg).to(args.device).eval()
pipes=[make_pre_post_processors(cfg,pretrained_path=str(p), preprocessor_overrides={"device_processor": {"device": args.device}}) for p in (src,args.converted.resolve())]
errors=[[],[]]
with torch.inference_mode():
 for s in loader:
    obs={k:v for k,v in s.items() if k.startswith('observation.')}
    obs['observation.state'][:,FINGERS]*=1.57
    gt=s['action'].clone()
    gt[:,FINGERS]*=1.57
    for i,(pre,post) in enumerate(pipes):
        pred=post(pol.predict_action_chunk(pre(dict(obs)))[:,0]).cpu()
        errors[i].append((pred-gt).abs())
for a in errors:
 err=torch.cat(a)
 print(len(err),'hand',err[:,FINGERS].mean().item(),'thumb+index',err[:,[7,10,25,28]].mean().item(),'arm',err[:,list(range(7))+list(range(18,25))].mean().item(),'base',err[:,36:].mean(0).tolist(),flush=True)
