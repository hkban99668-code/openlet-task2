# OpenLET 5W 任务二 — Windows 实验进度

- 最近更新时间：**2026-12-28 18:50:38（北京时间 / UTC+8）**
- 同步分支：`progress/windows`；固定进度页：`handoff/windows/STATUS.md`
- 仓库：https://github.com/hkban99668-code/openlet-task2
- 自动生成说明：本页由 Windows 端同步脚本生成，只读取已落盘的汇总结果与本机维护的会话笔记；**不检查进程状态，不从“正在运行”推断实验结论**。
- 公开安全说明：仅发布经检查的 Markdown / 汇总 CSV / JSON / 小图；权重、原始日志、录像、ROS bag、凭据与私有路径均留在本机。

## 1. 最近有效计分回合

- **实验编号**：`R11-rad40_28`（round11）
- **模型版本**：ACT-clean-100k + SG100 弧度缩放统计（仅 n_action_steps=40；计时路径未改）
- **seed**：28；有效期数：1；状态：有效计分
- **总分**：0（grasp 10 / base_arrivals 0 / place 0 / time_penalty -20 / over_sec 31.503 s）
- **运行频率**：循环 9.2 Hz；推理均值 10.7 ms；记录相机频率 - Hz
- **改动**：SG100 hand stats replaced with validated radian version only (weights unchanged; config n_action_steps=40 as act40_28); pre-timing-fix control
- **备注**：valid; CMD first close +3.659s / feedback +3.827s, max 1.37/1.34 rad sustained; box1/box2 z rise <=0.77/0.63mm, lifted flags transient 0.144/0.095s, held2 0.067s non-overlapping, no stable lift; base path 2.69m, official base_arrivals 0, place 0

### 全部已落盘回合

| 实验编号 | 模型版本 | seed | 有效期数 | 总分 | grasp | base_arrivals | place | time_penalty | over_sec (s) | 循环 Hz | 推理 ms | 相机 Hz | 状态 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| R8-orig28 | ACT-clean-100k（原版权重/统计，n_action_steps=100） | 28 | 1 | 0 | 20 | 0 | 0 | -20 | 34.244 | 9.22 | 13.1 | 2.74 | 有效计分 |
| R8-rad100_28 | ACT-clean-100k + SG100 弧度缩放统计（n_action_steps=100） | 28 | 1 | 0 | 10 | 0 | 0 | -20 | 32.698 | 9.22 | 13.1 | 2.73 | 有效计分 |
| R8-rad10_28 | ACT-clean-100k + SG100 弧度缩放统计（n_action_steps=10） | 28 | 1 | 0 | 0 | 0 | 0 | -20 | 36.085 | 8.87 | 26 | 2.35 | 有效计分 |
| R9-act10_28 | ACT-clean-100k（原版权重/统计，仅 n_action_steps=10） | 28 | 1 | 0 | 0 | 0 | 0 | -20 | 26.833 | 10.03 | 23.5 | 2.75 | 有效计分 |
| R10-act40_28 | ACT-clean-100k（原版权重/统计，仅 n_action_steps=40） | 28 | 1 | 0 | 10 | 0 | 0 | -20 | 33.746 | 9.2 | 13.5 | 3.42 | 有效计分 |
| R11-rad40_28 | ACT-clean-100k + SG100 弧度缩放统计（仅 n_action_steps=40；计时路径未改） | 28 | 1 | 0 | 10 | 0 | 0 | -20 | 31.503 | 9.2 | 10.7 | - | 有效计分 |
| R11-rad40_28_timingfix | ACT-clean-100k + SG100 弧度缩放统计（仅 n_action_steps=40；清理后移至官方结算后的单独计时验证） | 28 | 1 | 0 | 0 | 0 | 0 | -20 | 25.945 | 9.19 | 14.8 | - | 有效计分 |

## 2. 未完成 / 无效回合（不计入分数）

| 实验编号 | 模型版本 | seed | 状态 | 原因 |
|---|---|---|---|---|
| R9-act10_28-aborted | ACT-clean-100k（原版权重/统计，仅 n_action_steps=10） | 28 | 未完成/无效（不计入） | 运行中主机休眠约 11 小时，评测墙钟超时，valid_rounds=0，已归档并排除；随后重跑得到有效回合 R9-act10_28。 |

## 3. 已验证的结论

- Issue #2 计分器源码核对：Task2Scorer 常量 BASE_TIME_SEC=45.0、OVER_PENALTY_PER_SEC=1.0、OVER_PENALTY_CAP=20.0；over=end-start-45，penalty=min(20, over)，time_penalty=-round(penalty,3)，total=max(0, grasp+base_arrivals+place+bonus-penalty)；grasp=10*len(lifted)，base_arrivals=20*min(visits,2)，place=15*len(placed)，全部完成 bonus=10。README 写 60 s 与代码/日志不符，实际生效为 45 s（两局 over_sec 均与 45 s 完全吻合）。里程碑为粘滞集合，查看器按 10 Hz 采样（标志短于采样周期可能漏采）。
- Issue #2 计时起点/结算点：计分时钟在模型入口处理 /simulator/start 时启动（model score clock started），此前 3 步 warmup 不计分；本任务无官方 /simulator/success，650 步后由 reset 触发结算，模型入口先 finalize score 再完成 observer 采样与写分，finish_reason=reset。
- Issue #2 round10 act40_28 计时拆分：官方 78.746 s（over_sec 33.746 + 45）。首步日志相对计分起点 +0.307 s；首末日志跨度 70.570 s；末步日志到官方结算 7.869 s，其中 R3DIAG 到关闭环境的清理块 7.218 s、R3GC（policy.reset+GC+清缓存）0.550 s、env.close 0.067 s，其余为日志/重置调用等。78.746−70.570=8.176 s 的差值 = 0.307 s 前置 + 7.869 s 收尾；录像编码未开启（R3_SAVE_FRAMES=0），不占计分时间。round11 rad40_28 同样复核为清理块 5.109 s + R3GC 0.401 s（官方 76.503 s）。
- Issue #2 清理改动：仅将 run_single_episode 末尾的 gc.collect/torch.cuda.empty_cache 与 episode 外的 policy.reset/gc.collect/torch.cuda.empty_cache 移到 reset 服务调用与官方结算之后；原文件已备份；计分逻辑、650 步上限、成功条件、底盘死区、reset 服务与 scorer 结算流程均未改；未重训、未提交官网。
- Issue #2 单独计时验证 rad40_28_timingfix（seed 28，同一模型，非 rad40 对照的一部分）：有效计分，finish_reason=reset，650 步；总分 0（grasp 0、base_arrivals 0、place 0、time_penalty -20.0、over_sec 25.945）→ 官方计分 70.945 s，较 rad40_28 少 5.558 s。首步日志相对计分起点 +0.175 s，首末日志跨度 70.594 s，末步日志到官方结算仅 0.186 s（清理块 0.022 s、env.close 0.114 s）；官方结算后约 6.15 s 才打印 R3GC（gc_time=6.119 s），证实清理已移出计分段。该局 grasp 0 与 rad40_28 的 grasp 10 不同，不作为抬箱结论对照。
- round11 rad40_28 模型核对：模型目录由已验证的弧度统计 100 步模型完整复制，仅将 config.json 的 n_action_steps 100→40；权重 SHA-256 6f25516e443d42a8f4a7e6273dd829ea39655dd839a6270892ed1083032c969b 与原版一致；归一化统计 SHA-256 51dfdf92bd55d6217c389f4ae9f631f9538d8a2647a522d7d0349664341a4e0a（弧度版）；与 act40 原版统计相比仅 action/observation.state 手指通道 [7..17, 25..35] 变化，缩放比例 1.570000，其余通道最大差 0。未重训。
- round11 rad40_28 官方结果：seed 28 有效计分（valid_rounds=1，finish_reason=reset，650 步，计分时长 76.503 s）；总分 0（grasp 10、base_arrivals 0、place 0、time_penalty -20.0、over_sec 31.503 s）；循环频率约 9.196 Hz（649/70.577 s），平均推理 10.67 ms；对照回合使用原计时路径（清理改动之前），未混入计时优化。
- round11 rad40_28 手部闭手：阈值仍为 joint0 q>0.157；左右手命令首次越阈 +3.659 s（q=0.177），反馈首次越阈 +3.827 s（q=0.266），第一短脉冲后于命令 +6.860 s / 反馈 +6.961 s 进入持续闭手直至回合末，最大命令 1.366/1.367 rad、最大反馈 1.340/1.342 rad；较 act40_28 的峰值 0.645 rad 显著增强，但仍未稳定抬箱。
- round11 rad40_28 抬箱核对（无持续离桌证据）：box1 中心最大升高 +0.766 mm（+8.577 s），>0.5 mm 共 0.051 s，无 >1 mm 时段；box2 最大升高 +0.625 mm（+8.514 s），>0.5 mm 共 0.014 s，无 >1 mm 时段。官方 lifted 标志为瞬态：box1 三段合计 0.144 s（8.502–8.543、12.454–12.481、12.504–12.581 s），box2 一段 0.095 s（8.447–8.542 s）；held1 全程 false，held2 仅 8.367–8.434 s（0.067 s），与 lifted/升高均不重合；稳定抬箱（≥5 mm 连续 ≥0.5 s）定义下无，持续离桌 0 s。官方 grasp 10 来自瞬态 lifted 标志被计分器采到，不代表持续搬起。
- round11 rad40_28 遥测缺口：monitor 仅记录箱体中心 xyz，不记录箱体姿态/四元数、碰撞几何与接触力；原始 rosbag 也缺箱体位姿/接触 topic。官方 lifted 条件为无桌面支撑且全部碰撞几何高于桌面（无最小抬高），中心升高 <0.8 mm 时仍可能因倾斜触发；现有数据能证明无持续离桌，但不能还原倾角。该对照回合相机帧与 recorder CSV 因启动脚本路径编码问题未生成，手/箱结论基于 monitor、sg CSV 与 rosbag 位姿提取。
- round11 rad40_28 手腕-箱相对位姿：首次闭手时 eef（手腕端）高于箱中心约 0.365 m；事件窗口内左手相对 box2 水平距约 0.166 m、dz +0.182 m，右手相对 box1 水平距约 0.33 m、dz +0.207 m；全程最小三维距 L-box2 0.227 m、R-box1 0.363 m，均未形成双手夹持同一箱的几何。
- round11 rad40_28 底盘：实际路径 2.691 m、最大离起点 1.377 m、终点约 (-1.008, 0.938) m、yaw 顺时针累计约 -244°；说明底盘在较大指令下可动，但两箱从未进入传送带足迹（flags&2）或放置（flags&4），官方 base_arrivals=0、place=0；两箱在瞬态 lifted 外保持桌面支撑，最终仍在桌面。
- round10 act40_28 配置核对：模型由 round9 的 act10 模型完整复制；config.json 仅 n_action_steps 10→40（chunk_size 100 不变），与原版 100k 相比仅 100→40；权重 SHA-256 6f25516e…c969b，归一化统计及 processor 文件一致。仿真环境、初始化、650 步上限、计分规则与底盘死区未改，未重训、未提交官网。
- round10 act40_28 seed 28 有效计分（r10act40_28，finish_reason=reset，valid_rounds=1）：总分 0（grasp 10 + base_arrivals 0 + place 0 - time_penalty 20.0，原始 -10 截断为 0；over_sec 33.746 s）；循环 9.197 Hz（649/70.570 s），平均单步 0.1086 s，平均推理 13.48 ms；相机回合内约 3.42 Hz（图像龄 0.287 s）；底盘水平位移 0.0369 m，底盘到达 0。
- round10 act40_28 双手闭手：命令首次越阈均在 +3.505 s（q=0.2308），反馈首次越阈均在 +3.630 s（q=0.1873），首个脉冲峰值 0.6349/0.5789，后续最高 0.6450/0.6451；反馈滞后命令 0.125 s，左右对称。与 round9（n_action_steps=10 手全程未闭合）不同，n_action_steps=40 执行到了闭手阶段。
- round10 act40_28 抬箱核对（无持续离桌证据）：box1 最大抬升 +0.53 mm，state_box_1 在 +23.1264–23.1602 s 出现 lifted 标志 34 ms，计分器据此给出 grasp 10；state_held1 全程 false。box2 最大抬升 +50.8 mm（+23.170 s），>5 mm 持续 0.416 s，随后落回桌面并永久平移约 48.5 mm；state_box_2 从未 lifted；state_held2 仅 +11.81–12.01 s 短暂 true（合计 0.128 s，与隆起不重合）。结论：即使触发 lifted 也无持续离桌证据，grasp 10 不代表真实搬运成功；base_arrivals 0、place 0。
- round10 act40_28 分析图（公开小图）：[闭手命令/反馈与箱体高度](figures/fig_act40_28_hand_box.png)。
- round8 三局（seed 28，均为有效计分回合）：orig28、rad100_28、rad10_28 总分均为 0，base_arrivals 与 place 均为 0；无有效正分，因此未做 seed 28–32 配对验证，也未提交比赛官网。
- round9 act10_28：相对 orig28 仅修改 config.json 的 n_action_steps 100→10（权重与归一化统计不变，权重 SHA-256 与交接一致）；seed 28 为有效计分回合，总分 0（grasp 0、base_arrivals 0、place 0、time_penalty -20.0、over_sec 26.833 s，650 步）。
- round9 act10_28 闭手步号（离线重建完整 100 步，已用实录前 10 步校验 65/65 块：base 最大误差 1.0e-6 m/s、手裁剪后最大误差 5.8e-11）：按项目 SG100 判据（joint0，ratio 0.1，阈值 q>0.157），65 块左右手首次到达闭手阈值均在第 22–36 步；前 10 步达到 0/65，仅第 11–100 步达到 65/65，即每 10 步重规划、只下发每块前 10 步会截掉约第 22 步开始的闭手阶段。
- round9 act10_28 底盘失配层：冻结后 /cmd_vel 仍有 0.045–0.063 m/s 小速度脉冲（61 个），Ruckig 参考仍非零，但 MPC 输出 /humanoid_wheel/optimizedInput_mrt 在轮式 WBC 实现的逐轴硬死区（|vx|,|vy|<0.05 m/s、|wz|<0.05 rad/s → 0）之后仅剩 0.01288 m（1.12%）；最早与运动意图分叉的层是 MPC 输出层；61 个脉冲中 59 个被死区归零，2 个越 0.05 的脉冲兑现合计 6.98 mm。
- round9 act10_28 分析图（公开小图）：[闭手首次到达步号](figures/fig_hand_close_steps.png)；[底盘逐层全回合对照](figures/fig_base_overview.png)；[冻结后越阈值与归零脉冲对照](figures/fig_base_zoom_freeze.png)。
- round8 orig28 实录分析：/cmd_vel 为体坐标，活跃底盘指令集中在 chunk 起点短脉冲（约 30.8 s 活跃）；指令积分远大于实际位移；箱体从未真正抬离桌面（grasp 20 来自瞬态 lifted 标志）；相机回合内约 3 Hz；ACT 动作队列约每 100 步才更新一次观测。
- round9 act10_28 中“把 n_action_steps 缩短到 10 就能让手更早闭合”的预期被该局结果证伪（手全程未闭合）；round10 将 n_action_steps 增至 40 后闭手阶段被执行，验证了执行步数截断这一方向。

## 4. 仍待验证的假设（不是结论）

- [待验证] 假设 E（部分验证/待进一步验证）：弧度统计 + n_action_steps=40 下双手已持续闭合（最大 1.37 rad），但箱体仅出现 <0.8 mm 中心升高与瞬态 lifted 标志，无稳定抬箱；手腕端全程高出箱中心约 0.18 m 且未形成双手夹持同一箱，提示手部接近位置/姿态或抓取接触仍是主要问题，需后续遥测/接触分析验证。
- [待验证] 假设 D（待验证）：若小速度脉冲能越过 MPC 输出 0.05 硬死区（提高脉冲幅度/持续时间或调整死区相关部署参数），底盘位移可恢复；本轮保持死区参数未验证。rad40_28 中较大底盘指令下实际行驶 2.69 m，说明死区只阻挡小速度脉冲，不是所有底盘运动。

## 5. 当前阻塞

- 尚无任何有效正分回合（rad40_28 与 act40_28 总分均为 0；rad40 仅瞬态 lifted 得 grasp 10，无稳定抬箱）；按交接约定，正分前不做 seed 28–32 配对验证、不提交比赛官网。
- 现有遥测缺少箱体姿态/四元数、碰撞几何与接触力，无法还原瞬态 lifted 时的倾斜或接触细节；rad40_28 对照回合的相机帧与 recorder CSV 因启动脚本路径问题缺失（monitor/sg/rosbag 保留）。
- 本轮约束：不重训、底盘死区保持现有参数、不提交官网；进一步仿真实验需用户确认。

## 6. 下一步

- Issue #2 产物（计时拆分、rad40 对照分析、计时验证、汇总 CSV）已落盘本机；原始日志、录像、ROS bag 与权重不公开。
- 等待用户决定下一步排查/实验方向（例如手部接近位姿与箱体接触、补充箱体姿态/接触遥测），均需新仿真回合且需用户确认。
- 在有有效正分回合前，不做 seed 28–32 配对验证，不向比赛官网提交。

## 7. 当前排查任务

- **编号**：`issue2-timing-rad40-seed28`
- **主题**：Issue #2：拆解 45 s 计分时长来源，核实计分时钟/扣分封顶/结算点，并以 seed 28 单变量对照 rad40_28 验证弧度统计下 ACT 40 步的闭手与稳定抬箱
- **状态**：已完成（有效结果、计时拆分与阻塞已同步；rad40_28 未取得有效正分）
- **步骤清单（已落盘进度）**：
  1. 读取公开仓库最新 issue 与 handoff 材料，确认 issue #2 原文与约束 — 完成
  2. 核对计分器源码与现有 round10 日志：核实 45 s 预算、每秒 1 分/封顶 20 分、计分起点与 reset 结算点，并对齐 /simulator/start、首步、末步、结算与 reset 时间 — 完成（78.746 s = 0.307 + 70.570 + 7.869；8.176 s 主要来自清理块 7.218 s 与 R3GC 0.550 s，录像编码未开启）
  3. 仅在证实清理占时后，将清理/GC/policy.reset 移到官方结算之后，保留计分与正常结算流程，并单独运行计时验证回合 — 完成（rad40_28_timingfix 官方计分 70.945 s，较对照少 5.558 s；官方结算早于 R3GC 约 6.15 s；未混入 rad40 对照）
  4. 创建并校验 seed 28 单变量对照模型 rad40：仅把 SG100 手部统计替换为弧度版，n_action_steps=40，权重不变 — 完成（权重 SHA-256 6f25516e…c969b 不变；统计 SHA-256 51dfdf92…a4e0a；仅手指通道 ×1.570，其余差 0）
  5. 运行 rad40_28 有效回合并保存遥测/日志/结果，分析闭手、箱高、held/lifted 重合、稳定抬箱、底盘与官方分项 — 完成（有效计分，总分 0，无稳定抬箱）
  6. 落盘汇总 CSV、计时拆分/对照分析文档，更新 progress/windows 进度页并推送 — 完成
  7. 把进度提交链接与脱敏汇总回填到 GitHub issue #2 — 完成
- **下一步动作**：本轮已完成；rad40 仍未取得有效正分，等待用户决定下一步方向

## 8. 附件

- [汇总表 handoff/windows/summary.csv](summary.csv)
- [结构化状态 handoff/windows/status.json](status.json)
- 仓库既有交接材料：[handoff/README.md](../README.md)；[handoff/results/](../results/)

---
生成时间：2026-12-28 18:50:38（北京时间 / UTC+8）。若需人工更新，请修改本机会话笔记后触发同步脚本；请勿直接在 GitHub 网页上改写本页后与本机同步脚本并发冲突。
