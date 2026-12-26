# OpenLET 5W 任务二 · 双臂协同搬箱

最新接手入口为 [SG100 单位修复与 ACT / DP 仿真交接](handoff/sg100/README.md)。

新服务器接续见[训练与仿真交接](handoff/README.md)。第三、四轮评分和清洗对照配置已收入仓库。三组 ACT 对照训练尚未启动。

**2026-12-16**　第二轮已复核，第三轮待回传结果。按 [第三轮 ACT / DP 方案](ROUND3.md) 在现有 4060 Ti 上先测录像开销，再比较两种模型的 60k、100k 权重。[项目进度](STATUS.md)

[训练说明](TRAINING.md) · [离线比较](ACT_vs_DP_离线对比_20261211.md) · [第二轮逐回合评分](results/round2)

使用 [LeTools-Learning](https://github.com/LejuRobotics/LeTools-Learning/tree/8647bc58770ef8e79ba9526334d25a2259d505f9) 和 LeRobot 0.5.2。models 保存四套配置和校验清单。权重、数据、原始日志与上游源码单独存放。make_cfgs.py 和 offline_eval.py 通过 OPENLET_DATA_ROOT 和 OPENLET_OUTPUT_DIR 配置本地路径。前者在上游仓库根目录运行，会备份并改写训练 YAML。

## 第二轮复核（2026-12-16）

8 组共 41 次已计分尝试，重复使用部分种子。12 次有抓取分，0 次底盘到达，0 次放置，全部扣满 20 分。单回合抓取得分最高 20，所以最终全部为零。仅去掉罚分也无法证明完成了搬运。

ACT 60k 默认块长 100 在 E1 有 5/5 次抓取得分，E3 前五个相同种子只有 2/5，含第六次为 3/6。100k 的 C1/C2/C3 还同时改变了执行步数。当前无法判定 60k 更好或短块必然更差。离线评测持续提供示范观测，无法衡量底盘走偏后的恢复能力。

### 动作时间轴

取每组日志第一回合 Step 0 到 Step 20 的 Executing action 时间差。450 条训练示范前 20 步耗时 2 秒，横移速度积分 P10 / P50 / P90 为 0.218 / 0.265 / 0.295。以下将同一组模型指令分别按固定 0.1 秒与两次执行日志之间的实际时间间隔积分。

| 组 | 前20步秒数 | 固定间隔 ∑vyΔt | 日志间隔 ∑vyΔt |
|---|---:|---:|---:|
| C1 |7.295|0.267|1.064|
| C2 |6.221|0.294|0.993|
| C3 |8.147|0.216|1.073|
| E1 |7.323|0.248|1.159|
| E3 |7.058|0.238|1.073|

E1 首次推理另耗 15.057 秒，第一条与第二条动作相隔 2.275 秒。若底盘保持上次速度，横移指令积分会放大 4.7 倍。速度指令对持续时间敏感，手臂关节目标仍可接近目标姿态。指令超时、限速、碰撞和仿真时间都会影响实际运动。日志只留首尾片段，缺乏里程计，无法据此确认实际位移、掉箱位置或全部回合的轨迹。

### 时间去了哪里

[评测循环](https://github.com/LejuRobotics/LeTools-Learning/blob/8647bc58770ef8e79ba9526334d25a2259d505f9/kuavo_deploy/src/eval/sim_auto_test.py#L248-L325) 在 env.step 返回观测后，同步转图、写 PNG，再把已经等待过的观测送入下次推理。E1 最后一回合每步 258 ms，推理 18 ms，执行含取观测 8 ms，剩余约 232 ms 位于执行计时结束到步结束之间，主要嫌疑是三路图像处理。该差值涵盖整个区间，尚未独立测量编码与磁盘写入。

另有回合末延迟。E1 末步结束 17:07:41.465，下次 reset 成功 17:08:46.166，相隔 64.7 秒。评分时长 45 + 187.541 = 232.541 秒，与 650 × 0.258 + 64.7 基本吻合。代码在 reset 前回读 PNG 并编码视频，可能额外计入墙钟。即便稳定 10 Hz，跑满 650 步也耗时 65 秒，仍会扣满 20 分。训练前 450 条示范中位长度 356 帧，约 35.6 秒。

### 最小对照

在评测客户端 LeTools-Learning 根目录应用本仓库的 skip-video.patch，默认沿用原流程。设置环境变量后跳过录像和回合末编码，保留策略相机输入。仅用于本地诊断。

```bash
git apply --check /path/to/openlet-task2/skip-video.patch
git apply /path/to/openlet-task2/skip-video.patch
export OPENLET_SKIP_VIDEO=1
```

用 E1 原配置、ACT 60k、100 步块、seed 28–32 做录像开关配对。关闭开关用 unset OPENLET_SKIP_VIDEO。记录首帧推理、动作间隔分布、观测时间戳、/cmd_vel、仿真位姿、抓取后箱体相对位置和 reset 时刻。对照步长能否回到 0.1 秒、底盘是否到达。若频率恢复仍失败，在相同初始场景以 10 Hz 回放匹配示范，比较实际转角和位移。示范也偏离就检查控制与时钟，示范正常再查 ACT 在第 100 步重规划前后的观测、握持和速度跳变。保持评分器、步数上限和原始权重一致。

### 复算

```bash
python3 diagnose.py
uv run --with numpy --with pyarrow python diagnose.py ~/Downloads/round2 --data ~/openlet_ws/data/Embodied-Data-Manipulation-Challenge/sim/2026_5w_01/task2_box_move/lerobot
```

第一条只读仓库内评分。第二条还需要原始日志和 5W 数据集。
