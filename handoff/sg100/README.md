# OpenLET 5W 任务二 · ACT / DP 接手入口

**先用已训练的 ACT 100k 验证修正后的部署。** 清洗组用 448 条示范，排除 108、197，留出 450–499。模型输入是头部和双腕三路图像与 36 维双臂双手状态，输出是 39 维动作，最后三维为底盘速度 `vx, vy, vyaw`。实测训练使用 `kl_weight=10`、`chunk_size=100`、AdamW 学习率 1e-5、无学习率调度。队友的 66 分来自另一个任务。

## 可以在 CPU 完成

数据里双手 SG100 指令按 1.57 缩放过，当前仿真部署收发弧度。示范拇指闭合值约 1.3376，对应 2.1 rad，小指同样由约 1.9108 对应 3.0 rad。脚本只修正手部 22 维的输入和输出统计。它复制原模型权重到新目录，支持这批 ACT 的 MEAN_STD 与 DP 的 MIN_MAX。使用原始 checkpoint 执行一次，避免重复转换。对其他来源的 checkpoint，先核对数据单位和通道顺序。

从仓库根目录运行，先设置 `SOURCE` 为原始 ACT 100k 的 `pretrained_model` 路径，`OUT` 为本机候选目录。依赖 NumPy 和 safetensors。

```bash
python handoff/sg100/sg100_rad.py "$SOURCE" "$OUT/rad100/pretrained_model"
python handoff/sg100/sg100_rad.py "$SOURCE" "$OUT/rad10/pretrained_model" --steps 10
```

需要复算时，使用与训练匹配的 LeRobot 0.5.2、PyTorch、PyAV，将 `DATASET` 指向 LeRobot 数据根目录。脚本默认 CPU，原诊断在 GPU 上执行。DP 权重也可转换，转换时省略 `--steps`。

```bash
python handoff/sg100/compare_grip.py "$DATASET" "$SOURCE" "$OUT/rad100/pretrained_model"
python handoff/sg100/compare_horizon.py "$DATASET" "$SOURCE" --output "$OUT/horizon-errors.npz"
```

[离线结果](results.csv)保留两组测量。50 条留出示范每 25 帧取一帧，共 714 帧。对仿真弧度输入，手部误差由 0.271 降至 0.0053 rad。另一项使用 10 条留出示范的 3,591 帧，执行 100、20、10 步再预测的整体归一化 MAE 分别为 0.07588、0.04648、0.04284。10 步的逐帧转向速度误差更低，整回合转向积分误差更高，需要用闭环轨迹挑选。两项均为示范观测上的离线诊断。

## 后续仿真顺序

1. 先排除初始化故障。最近 ACT 两个修正版都在策略接管前失败，观察到目标肩角 -1.000 rad，控制器与传感器约停在 -0.664 rad。拉长等待与放慢抬臂都未稳定解决。记录 `/kuavo_arm_traj`、`/joint_cmd`、`/sensors_data_raw` 和 MPC 的计划超前或落后日志。保留官方初始姿态、碰撞检查和评分逻辑。
2. 初始化稳定后，用 [仿真模板](../eval/act-template.yaml) 跑单回合。确认 ROS 已报 `model entry: initialization complete`，再启动评测。将 `pretrained_path` 填成运行环境可见的候选目录。使用同一 seed 比较原版、弧度版 100 步、弧度版 10 步，先跑 28。每回合上限 650 步，观测频率目标为 10 Hz。每组保留抓取、底盘到达、放置、超时扣分和实际执行频率。汇总只接受种子匹配且确实计分的回合。
3. 拿到一局有效正分后，用 28–32 做配对验证，再决定提交。ACT 和 DP 的新旧权重比较使用各自一致的部署单位。若初始化和执行频率均正常，ACT 仍然抓放差，再用相同数据、种子和训练预算对照 `kl_weight=10` 与 `1`。

既有 v1.0 比赛包的启动验收发生在弧度修复之前。修正版目前有离线证据，尚缺整回合评分。比赛打包前应确认获选版本，并将 `eval_episodes` 设成 100 再走洁净重载与启动验收。

复算须在接手环境配备已有模型和数据。先阅读[总交接](../README.md)与[运行时清单](../runtime/ASSETS.md)。
