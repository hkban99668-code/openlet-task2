"""Write ACT and DP training configs for task2 (holds out episodes 450-499 for offline comparison)."""
import os
import shutil, yaml
from pathlib import Path

ROOT = os.environ.get("OPENLET_DATA_ROOT", "data/task2_box_move/lerobot")
OUT = os.environ.get("OPENLET_OUTPUT_DIR", "outputs")
d = Path("configs/train/lerobot")
for pol, bs in (("act", 8), ("diffusion", 16)):
    p = d / f"{pol}.yaml"
    orig = d / f"{pol}.yaml.orig"
    if not orig.exists():
        shutil.copy(p, orig)
    c = yaml.safe_load(open(orig))
    c["dataset"].update(repo_id="local/task2_box_move", root=ROOT, episodes=list(range(450)))
    c["training"].update(output_dir=f"{OUT}/{pol}_task2_v1", job_name=f"{pol}_task2_v1",
                         batch_size=bs, steps=100000, save_freq=20000, num_workers=16)
    c["wandb"]["enable"] = False
    yaml.safe_dump(c, open(p, "w"), allow_unicode=True, sort_keys=False)
    print("wrote", p)
