#!/bin/bash
set -euo pipefail
docker run --platform linux/amd64 --rm --gpus all -i shenzhi01_task2:latest python - <<'PY'
import hashlib
from pathlib import Path

import torch
from kuavo_deploy.config import load_kuavo_config
from kuavo_deploy.utils.policy_loader import load_native_policy_bundle

assert torch.cuda.is_available(), "CUDA unavailable in container"
device = torch.device("cuda")
cfg = load_kuavo_config("configs/deploy/deploy.yaml", task="auto_test")
assert (cfg.env.platform_type, cfg.inference.eval_episodes, cfg.inference.max_episode_steps) == ("5w", 100, 650)
model = Path(cfg.inference.pretrained_path)
with (model / "model.safetensors").open("rb") as checkpoint:
    assert hashlib.file_digest(checkpoint, "sha256").hexdigest() == "6f25516e443d42a8f4a7e6273dd829ea39655dd839a6270892ed1083032c969b"
policy, pre, post, _ = load_native_policy_bundle(model, device)
assert next(policy.parameters()).is_cuda
obs = {key: torch.zeros((1, *feature.shape), device=device) for key, feature in policy.config.input_features.items()}
with torch.inference_mode():
    action = post(policy.select_action(pre(obs)))
torch.cuda.synchronize()
assert action.shape == (1, 39) and torch.isfinite(action).all()
print("BOOT_OK CUDA", torch.cuda.get_device_name(), action.shape)
PY
