from audit import audit
import tempfile, json, yaml
from pathlib import Path
import pyarrow as pa, pyarrow.parquet as pq
with tempfile.TemporaryDirectory() as folder:
    root=Path(folder)
    (root/"meta").mkdir()
    (root/"data").mkdir()
    (root/"meta/info.json").write_text('{"fps":10,"total_episodes":500}')
    for broken in [True,False]:
        seq=[{"episode_index":i,"frame_index":j,"timestamp":0 if broken and i==2 else j*.1,"action":[float("nan") if broken and i==9 else 0.]*39,"observation.state":[0.]*36} for i in range(500) for j in range(3)]
        pq.write_table(pa.Table.from_pylist(seq),root/"data/fixture.parquet")
        out=root/str(broken)
        audit(root,out)
        if not broken:
            assert not (out/"groups.json").exists()
            continue
        g=json.loads((out/"groups.json").read_text())
        assert set(g["A_original"])-set(g["B_clean"])=={2,9}
        assert len(g["C_random"])==448
        for k in g:
            cfg=yaml.safe_load((out/k/"total/act_total.yaml").read_text())
            assert max(g[k])<450 and cfg["steps"]==60000 and cfg["policy"]["n_action_steps"]==100
    print("Synthetic checks passed")
