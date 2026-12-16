# 任务二训练说明

数据集采用 LeRobot v3 格式，共 500 条示范、178,710 帧，采样频率 10 Hz。训练使用编号 0–449，离线验证使用 450–499。

- 36 维状态依次包含左臂 7、左手 SG100 11、右臂 7、右手 SG100 11。
- 39 维动作在状态对应的关节之后增加底盘速度 vx、vy、vyaw。部署时启用 `env.5w_base_move`。
- 头部和双腕三路相机均为 480×640，使用 PyAV 解码 AV1。

## 生成配置与启动训练

在已安装项目依赖的 LeTools-Learning 根目录运行。将下方示例路径替换为本机路径。生成脚本会在首次运行时备份 ACT 和 DP 的 YAML，之后根据备份生成配置。

```bash
export OPENLET_DATA_ROOT="/path/to/task2_box_move/lerobot"
export OPENLET_OUTPUT_DIR="/path/to/outputs"
python /path/to/openlet-task2/make_cfgs.py
python kuavo_model/train.py --policy act
```

训练 DP 时将策略参数改为 `--policy diffusion`。离线评估脚本读取同一组环境变量。两个脚本默认从当前工作目录下的 `data/task2_box_move/lerobot` 读取数据，输出目录默认为 `outputs`。

模型目录中的 train_config.json 使用相对路径作为示例。复现实验时按实际数据和输出位置调整。
