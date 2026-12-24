"""Relocate the verified training configs for a new Linux GPU instance."""
import argparse
from pathlib import Path
import yaml

def main():
    p = argparse.ArgumentParser()
    p.add_argument("dataset", type=Path)
    p.add_argument("output", type=Path)
    a = p.parse_args()
    a.dataset = a.dataset.resolve()
    a.output = a.output.resolve()
    if not (a.dataset / "meta" / "info.json").is_file():
        p.error("dataset must contain meta/info.json")
    src = Path(__file__).resolve().with_name("final_clean_v1")
    a.output.mkdir(parents=True, exist_ok=False)
    for group in ("A_original", "B_clean", "C_random"):
        path = Path(group) / "total" / "act_total.yaml"
        cfg = yaml.safe_load((src / path).read_text(encoding="utf-8"))
        cfg["dataset"]["root"] = str(a.dataset)
        cfg["output_dir"] = str(a.output / "runs" / group)
        target = a.output / path
        target.parent.mkdir(parents=True)
        target.write_text(yaml.safe_dump(cfg, sort_keys=False), encoding="utf-8")

if __name__ == "__main__":
    main()
