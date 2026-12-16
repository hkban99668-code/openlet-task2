"""Open-loop offline comparison on held-out episodes 450-499 (not used in training).

Frames are decoded in parallel by a DataLoader in episode order and streamed through every
checkpoint at once. Per frame, each policy gets the recorded observation via select_action
(handles ACT chunking / DP observation history) and its action is compared with the recorded
action. This is NOT the competition score.
"""
import os
import json, sys, time
import numpy as np
import torch
torch.multiprocessing.set_sharing_strategy('file_system')
from lerobot.datasets.lerobot_dataset import LeRobotDataset
from lerobot.configs.policies import PreTrainedConfig
from lerobot.policies.factory import get_policy_class, make_pre_post_processors

ROOT = os.environ.get("OPENLET_DATA_ROOT", "data/task2_box_move/lerobot")
OUT = os.environ.get("OPENLET_OUTPUT_DIR", "outputs")
EPS = list(range(450, 500))
ckpts = sys.argv[1:]

ds = LeRobotDataset("local/task2_box_move", root=ROOT, episodes=EPS, video_backend="pyav")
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

models = {}
for ck in ckpts:
    path = f"{OUT}/{ck}/pretrained_model"
    cfg = PreTrainedConfig.from_pretrained(path)
    cfg.device = "cuda"
    pol = get_policy_class(cfg.type).from_pretrained(path, config=cfg).to("cuda").eval()
    pre, post = make_pre_post_processors(cfg, pretrained_path=path)
    models[ck] = (pol, pre, post)
errs = {ck: [] for ck in ckpts}

loader = torch.utils.data.DataLoader(ds, batch_size=None, shuffle=False, num_workers=16, prefetch_factor=4)
torch.manual_seed(0)
cur_ep, t, n = None, time.time(), 0
for s in loader:
    ep = int(s["episode_index"])
    if ep != cur_ep:
        for pol, _, _ in models.values():
            pol.reset()
        cur_ep = ep
    obs = {k: v for k, v in s.items() if k.startswith("observation.")}
    obs["task"] = s["task"]
    gt = s["action"].numpy()
    for ck, (pol, pre, post) in models.items():
        with torch.inference_mode():
            a = post(pol.select_action(pre(dict(obs))))
        errs[ck].append(np.abs(a.squeeze(0).float().cpu().numpy() - gt))
    n += 1
    if n % 2000 == 0:
        print(f"{n}/{len(ds)} frames, {time.time()-t:.0f}s", flush=True)

results = {}
for ck in ckpts:
    err = np.stack(errs[ck])
    r = {"帧数": len(err), "归一化平均误差(全部39维)": round(float((err / std).mean()), 4)}
    for g, idx in groups.items():
        r[f"{g}_平均绝对误差"] = round(float(err[:, idx].mean()), 4)
        r[f"{g}_归一化误差"] = round(float((err[:, idx] / std[idx]).mean()), 4)
    results[ck] = r
    print(ck, json.dumps(r, ensure_ascii=False), flush=True)
json.dump(results, open(f"{OUT}/offline_eval_results.json", "w"), ensure_ascii=False, indent=1)
print("DONE")
