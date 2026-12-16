# OpenLET 任务二 第二轮仿真评测：诊断与改参试验（给 4060 Ti 上的 Claude Code）

## 0. 背景（第一轮结果，2026-12-12）

- 环境沿用第一轮：WSL2 Ubuntu-24.04 + 官方仿真镜像 `kuavo_opensource_mpc_wbc_img:0.6.1-gpu`，脚本在 `C:\Users\<用户名>\openlet_setup\`，评测命令见第一轮报告「复跑命令」。
- ACT 100k：20 回合平均 0 分。16/20 回合抓到箱子，但 base_arrivals 和 place 全为 0。
- DP 100k：20 回合平均 1.25 分，只有 seed 44 拿到 25 分。
- 所有回合都跑满 650 步，超时罚分每回合都封顶 -20。

日志分析（eval_act20c.log / eval_dp20.log）发现的问题：

1. **控制频率只有约 3.5Hz**，训练数据是 10Hz：650 步 ACT 用了约 187 秒，DP 用了约 316 秒。推理每步只要约 0.03 秒（ACT）或 0.09 秒（DP），rate.sleep 和 get_obs 都很短，剩下约 0.24 秒/步花在别处。怀疑是仿真跑得比真实时间慢，可能和 16GB 内存、WSL 用了 swap 有关。
2. **ACT 每 100 步完全重复一遍同样的动作**：先合手，然后底盘 vyaw≈-1.2 原地转，接着 vy≈-0.3，然后又回到开头。原因是模型配置 `n_action_steps=100`，一次预测 100 步后全部开环执行，中间不看画面。
3. **DP 几乎不动**：手一直张开（约 0），手臂停在初始姿势，底盘只有很小的常数速度（vx≈0.01，vy≈-0.035）。DP 用 `n_obs_steps=2`（两帧历史），在 3.5Hz 下两帧间隔被拉长到训练时的约 3 倍，怀疑这是原因之一。

本轮目标：**不重新训练**，先找到能让分数明显变化的评测设置，并确认上面的怀疑。

## 1. 硬性规则（和第一轮一样）

- 不改官方仿真镜像，不改评分逻辑（`task_scorer.py`），`max_episode_steps` 保持 650。
- **不向比赛官网提交任何东西。**
- 每回合会在仿真容器 `/root/.ros` 生成约 500MB rosbag，跑完一组就清理，别让 D 盘写满。
- 原始模型目录只读，改参一律在**复制出来的新目录**里改。
- 每个试验结束后把 `average.json` 和日志另存到 `D:\openlet_eval\results\round2\`，文件名带试验编号。

## 2. 试验 A：先查速度问题（最先做，约 30 分钟）

目的是搞清楚「为什么每步要 0.29 秒」，以及评分用的是真实时间还是仿真时间。

A1. **看评分怎么计时。** 打开仿真侧 `utils/task_scorer.py`（Task2Scorer），找到算 `over_sec` 和 45 秒预算的代码，确认用的是 `time.time()`（真实时间）还是 `rospy.get_time()` / `/clock`（仿真时间）。把相关代码行抄进报告。

A2. **测仿真的实时率（RTF）。** 场景起来、模型还没开始跑时，在仿真容器里：
```bash
rosparam get /use_sim_time
rostopic hz /clock          # 如果有 /clock
```
再写个小脚本，同时记录 10 秒真实时间内 `rospy.get_time()` 前进了多少，算出 RTF = 仿真秒 / 真实秒。分两种情况各测一次：只开仿真；仿真 + 模型推理同时跑。

A3. **看是不是内存/swap 拖慢。** 跑评测时另开一个终端：
```bash
free -h; vmstat 1 30        # 看 si/so 列是否持续不为 0
nvidia-smi --query-gpu=utilization.gpu,memory.used --format=csv -l 2
top -o %CPU                 # 看 mujoco / mpc / wbc 进程 CPU 占用
```
如果 swap 一直在换入换出，试着在评测期间关掉 Windows 上其他占内存的程序（浏览器等）后重测 RTF。

A4. **拆分每步耗时。** 在评测端主循环（`kuavo_deploy` 里调用 `env.step` 的地方）临时加计时日志，分别记录：get_obs、推理、发布动作、`env.step` / 等待仿真反馈、rate.sleep。跑 1 个回合的前 100 步即可，把各项平均耗时写进报告。这个改动只用于诊断，做完恢复原样。

**A 的结论要回答：** 慢在哪一环；评分是否用真实时间；如果是真实时间，官方评测机（更快的机器）上的超时是否会小很多。

## 3. 试验 B：确认底盘命令真的生效（约 20 分钟）

B1. 确认第一轮用的 deploy 配置（`configs/deploy/deploy_sim_act20.yaml`、`deploy_sim_dp20.yaml`）里 `5w_base_move: true`，`ros_rate: 10`。

B2. 跑 1 个回合，同时在仿真容器里：
```bash
rostopic echo /cmd_vel
```
对照评测日志里模型输出的 action 最后三维（vx, vy, vyaw），确认数值一致、单位一致（是否有额外缩放或限幅）。

B3. **回放示范动作（最有价值的检查）。** 从训练数据里取 1 条示范（任务二 LeRobot 数据，比如 episode 0），把它记录的 39 维 action 按 10Hz 逐步发给仿真（不经过模型，开环回放）。看底盘能不能大致走到箱区、手臂能不能做出抓取。
- 如果回放都走不到 → 问题在底盘执行或坐标约定，不在模型。
- 如果回放能走到 → 底盘链路正常，问题在模型或频率。
`kuavo_deploy/offline_bag_eval.py` 和 `go_bag_path` 相关代码可以参考；实在不好做就跳过 B3，写明原因。

## 4. 试验 C：ACT 改「每次执行几步」（重点，不用重训）

LeTools 同步推理模式下，每次执行多少步由模型目录里 `config.json` 的 `n_action_steps` 决定（当前 `chunk_size=100, n_action_steps=100`）。复制模型目录后改这个字段：

| 编号 | 目录名 | 改动 |
|---|---|---|
| C1 | `act100k_n20` | `n_action_steps: 20` |
| C2 | `act100k_n10` | `n_action_steps: 10` |
| C3 | `act100k_te` | `n_action_steps: 1`，`temporal_ensemble_coeff: 0.01`（时间集成，每步都推理再加权平均） |

```bash
cp -r models/act_task2_v1/100000/pretrained_model models/act100k_n20
python3 - <<'EOF'
import json; p='models/act100k_n20/config.json'
c=json.load(open(p)); c['n_action_steps']=20; json.dump(c,open(p,'w'),indent=2)
EOF
```
C3 要同时改两个字段。lerobot 0.5.2 的 ACT 要求开时间集成时 `n_action_steps` 必须是 1，如果加载报错，把报错原文写进报告。

**做法：** 每个设置先跑 **5 回合（seed 28–32）** 快速筛选；平均分或「base_arrivals>0 的回合数」明显好于第一轮的，再补到 20 回合（seed 28–47）。

## 5. 试验 D：DP 改参（不用重训）

DP 当前：`n_obs_steps=2, horizon=16, n_action_steps=8, num_inference_steps=10`。

| 编号 | 目录名 | 改动 |
|---|---|---|
| D1 | `dp100k_n4` | `n_action_steps: 4`（更频繁重新看画面） |
| D2 | `dp100k_n12` | `n_action_steps: 12`（减少推理次数，让单步更快） |

同样先各跑 5 回合（seed 28–32）。另外请在 D1 的日志里检查：两帧观测之间实际隔了多少秒（训练时是 0.1 秒）。

## 6. 试验 E：6 万步模型

用第一轮流程直接跑 `act_task2_v1/060000` 和 `diffusion_task2_v1/060000` 各 5 回合（seed 28–32）。如果 C 组找到了更好的 `n_action_steps`，ACT 60k 也用同样的设置。

## 7. 建议顺序与时间

1. A（速度诊断）→ 2. B1、B2（底盘核对）→ 3. C1、C2、C3 各 5 回合 → 4. D1、D2 各 5 回合 → 5. 最好的 1–2 个设置补到 20 回合 → 6. E → 7. B3（回放示范，如有时间）。

每 5 回合大约 20–40 分钟（按第一轮速度），整套大约 6–8 小时，可以分两天跑。

## 8. 输出要求

在 `D:\openlet_eval\results\round2\` 下写一份 `第二轮评测结果_日期.md`，包含：

1. **试验 A 的结论**：每步耗时拆分表、RTF 数值、评分计时方式（附代码行）、swap 情况。
2. **试验 B 的结论**：`/cmd_vel` 与模型输出是否一致；B3 回放结果（做了的话）。
3. **总表**：每个试验一行，列出 编号、模型、改动、回合数、平均分、有 grasp 的回合数、有 base 到达的回合数、有 place 的回合数、平均 over_sec、平均每步耗时。
4. 每个试验的逐回合表（格式同第一轮）。
5. 你的判断：哪个设置最好，下一步应该在训练侧改什么。

然后把 `round2` 文件夹整个压缩成 `round2.zip`（日志很大的话，只保留每个试验日志的前 3000 行和最后 3000 行）。
