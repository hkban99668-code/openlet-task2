# 第 16 轮 · ACT 换块时双手指令的 5 步过渡

[Issue #6 指令](https://github.com/hkban99668-code/openlet-task2/issues/6#issuecomment-8253791360) · [上一轮的逐步复盘](../round15/BOUNDARY.md) · [对照组成绩](../round15/PAIRS.md)

## 20:30 启动 C

- 沿用 A 的 v1.1.2 镜像、ACT 100k、原手部量纲、100 步动作块、直接 auto_test、650 步上限。先 31 后 30。使用同一独立虚拟显示、RTX 4060 Ti 和三路 640×480 相机，显示环境与上一轮 32 一致。与历史 A 的 30、31 比较时保留显示与负载差异，未重复运行 A。Windows 不提交官网。
- [唯一策略改动](bridge/reflex.py)在每局重新初始化。每次新块首条双拇指各比上块最后下发目标减少至少 0.4 rad，才对 22 维手部做 5 步线性过渡。第 k 步用 (1−k/5) × 上块末值 + (k/5) × 本步原目标，第 5 步完全恢复。上块末值按原动作与 SG100 限幅还原。臂、底盘、观测、调度、物理、评分和初始化保持原样。策略不读种子、真值、接触或评分。
- 离线[自检代码](bridge/test_bridge.py)及[输出](bridge/offline.txt)已覆盖触发、临界值、单侧未达阈值、无回落、第五步、重置、多次换块和其他维度恒等。复现时在 bridge 目录先执行 `python3 test_bridge.py`，再用 `python3 inject.py 原版sim_auto_test.py路径`。仅把生成的 sim_auto_test.py 和 reflex.py 只读挂载到镜像对应评估目录，生成文件 SHA-256 为 `5a2899a30db2d1f221025f45945aba5a8bee6b36ff845e4defadd1b07df8acd3`。
- 判定按触发前是否已持箱区分。若没有触发或未形成持箱，保留成绩并标明无法检验机制。仅延后掉箱而未改善到达与放置，不升版。无可核实的已授权 Windows 至 Mac 下载目录私有传输路径，未发送文件、未开端口或外链。
