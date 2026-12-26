"""Convert the normalized SG100 channels of 5W task 2 to radians in a new inference directory."""
import argparse
import json
from pathlib import Path
import shutil
import tempfile

import numpy as np
from safetensors.numpy import load_file, save_file

FINGERS = np.r_[7:18, 25:36]
SCALE = 1.57


def convert(source, dest, steps):
    if dest.exists():
        raise FileExistsError(dest)
    cfg = json.loads((source / "config.json").read_text())
    if steps is not None:
        assert cfg["type"] == "act" and 1 <= steps <= cfg["chunk_size"]
        cfg["n_action_steps"] = steps
    cfg["pretrained_path"] = None
    dest.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
        work = Path(tmp) / "pretrained_model"
        work.mkdir()
        shutil.copyfile(source / "model.safetensors", work / "model.safetensors")
        (work / "config.json").write_text(json.dumps(cfg, indent=2))
        for name, processor in [("policy_preprocessor.json","normalizer_processor"),
                                ("policy_postprocessor.json","unnormalizer_processor")]:
            config = json.loads((source / name).read_text())
            step, = [s for s in config["steps"] if s["registry_name"] == processor]
            assert step["config"]["norm_map"]["ACTION"] in ("MEAN_STD","MIN_MAX")
            filename = step["state_file"]
            assert Path(filename).name == filename
            stats = load_file(source / filename)
            assert 1.90 < stats["action.max"][15] < 1.93, "check dataset units before conversion"
            for key, tensor in stats.items():
                prefix, field = key.rsplit(".", 1)
                if prefix not in ("action", "observation.state") or field == "count":
                    continue
                assert tensor.shape == ((39,) if prefix == "action" else (36,))
                tensor[FINGERS] *= SCALE
            save_file(stats, work / filename)
            shutil.copyfile(source / name, work / name)
        work.rename(dest)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("dest", type=Path)
    parser.add_argument("--steps", type=int)
    args = parser.parse_args()
    convert(args.source, args.dest, args.steps)
