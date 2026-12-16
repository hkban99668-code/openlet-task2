# OpenLET 任务二｜接续入口

任务为双臂协同搬箱。本目录是已存在的真机赛工作目录。训练仓库、数据和离线环境从 workspace 链接进入原有的 openlet_ws 目录。

| 材料 | 位置 |
|---|---|
| Mac 环境教程和环境／数据 SOP | 本目录的 OpenLET 开头的 Markdown |
| 训练说明 | [训练说明](TRAINING.md) |
| ACT / DP 离线对比和评测脚本 | ACT_vs_DP_离线对比_20261211.md、offline_eval.py |
| Windows 4060 Ti 评测步骤和诊断方案 | 4060Ti仿真评测任务说明_给ClaudeCode.md、4060Ti第二轮评测试验说明_给ClaudeCode.md |
| ACT / DP 模型 | models/，各有 60k、100k 目录；原有 models.zip 也在本目录 |
| 训练代码、数据、离线依赖 | workspace/LeTools-Learning、workspace/data、workspace/offline |

## 进度

- 12 月 11 日的离线评估报告中，100k 模型的总体动作误差为 ACT 0.067、DP 0.056。
- 12 月 12 日的第二轮方案记载了第一轮 4060 Ti 仿真结果：各 20 回合，ACT 平均 0 分、DP 平均 1.25 分。控制循环约 3.5 Hz，训练数据为 10 Hz。
- 12 月 16 日已复核第二轮 41 回合。评分在 results/round2，日志片段在 ~/Downloads/round2。

## 下次开工

按 [README](README.md) 做 ACT 60k 同种子录像开关对照，记录底盘位姿和实际控制周期。
