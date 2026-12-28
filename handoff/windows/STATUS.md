# OpenLET 5W 任务二 — Windows 实验进度

- 最近更新时间：**2026-12-28 18:12:45（北京时间 / UTC+8）**
- 同步分支：`progress/windows`；固定进度页：`handoff/windows/STATUS.md`
- 仓库：https://github.com/hkban99668-code/openlet-task2
- 自动生成说明：本页由 Windows 端同步脚本生成，只读取已落盘的汇总结果与本机维护的会话笔记；**不检查进程状态，不从“正在运行”推断实验结论**。
- 公开安全说明：仅发布经检查的 Markdown / 汇总 CSV / JSON / 小图；权重、原始日志、录像、ROS bag、凭据与私有路径均留在本机。

## 1. 最近有效计分回合

- **实验编号**：`R10-act40_28`（round10）
- **模型版本**：ACT-clean-100k（原版权重/统计，仅 n_action_steps=40）
- **seed**：28；有效期数：1；状态：有效计分
- **总分**：0（grasp 10 / base_arrivals 0 / place 0 / time_penalty -20 / over_sec 33.746 s）
- **运行频率**：循环 9.2 Hz；推理均值 13.5 ms；记录相机频率 3.42 Hz
- **改动**：config.json n_action_steps 10->40 only (weights/stats unchanged; model r10_act40 copied from r9_act10)
- **备注**：valid; hands close from +3.505s cmd / +3.630s actual feedback; box1 lifted flag 34ms -> grasp 10 but z rise <=0.53mm; box2 transient z +50.8mm for 0.48s then fell back, no sustained off-table evidence; base_arrivals 0, place 0

### 全部已落盘回合

| 实验编号 | 模型版本 | seed | 有效期数 | 总分 | grasp | base_arrivals | place | time_penalty | over_sec (s) | 循环 Hz | 推理 ms | 相机 Hz | 状态 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| R8-orig28 | ACT-clean-100k（原版权重/统计，n_action_steps=100） | 28 | 1 | 0 | 20 | 0 | 0 | -20 | 34.244 | 9.22 | 13.1 | 2.74 | 有效计分 |
| R8-rad100_28 | ACT-clean-100k + SG100 弧度缩放统计（n_action_steps=100） | 28 | 1 | 0 | 10 | 0 | 0 | -20 | 32.698 | 9.22 | 13.1 | 2.73 | 有效计分 |
| R8-rad10_28 | ACT-clean-100k + SG100 弧度缩放统计（n_action_steps=10） | 28 | 1 | 0 | 0 | 0 | 0 | -20 | 36.085 | 8.87 | 26 | 2.35 | 有效计分 |
| R9-act10_28 | ACT-clean-100k（原版权重/统计，仅 n_action_steps=10） | 28 | 1 | 0 | 0 | 0 | 0 | -20 | 26.833 | 10.03 | 23.5 | 2.75 | 有效计分 |
| R10-act40_28 | ACT-clean-100k（原版权重/统计，仅 n_action_steps=40） | 28 | 1 | 0 | 10 | 0 | 0 | -20 | 33.746 | 9.2 | 13.5 | 3.42 | 有效计分 |

## 2. 未完成 / 无效回合（不计入分数）

| 实验编号 | 模型版本 | seed | 状态 | 原因 |
|---|---|---|---|---|
| R9-act10_28-aborted | ACT-clean-100k（原版权重/统计，仅 n_action_steps=10） | 28 | 未完成/无效（不计入） | 运行中主机休眠约 11 小时，评测墙钟超时，valid_rounds=0，已归档并排除；随后重跑得到有效回合 R9-act10_28。 |

## 3. 已验证的结论

- round10 act40_28 配置核对：模型目录由 round9 的 act10 模型完整复制；config.json 与 round9 的排序 JSON 差异仅 n_action_steps 10→40（chunk_size 100 不变），与原版 100k 相比仅 100→40；model.safetensors SHA-256 为 6f25516e443d42a8f4a7e6273dd829ea39655dd839a6270892ed1083032c969b（与原版期望一致），归一化统计及 processor 文件逐字节一致。仿真环境、初始化、650 步上限、计分规则与底盘死区未改，未重训、未提交官网。
- round10 act40_28 seed 28 为有效计分回合（r10act40_28，finish_reason=reset，valid_rounds=1）：总分 0（grasp 10 + base_arrivals 0 + place 0 - time_penalty 20.0，原始 -10 截断为 0；over_sec 33.746 s）；循环频率 9.197 Hz（649/70.570 s，平均单步 0.1086 s，平均推理 13.48 ms）；相机回合内约 3.42 Hz（cam_h 平均图像龄 0.287 s）；底盘水平位移 0.0369 m，底盘到达 0。
- round10 act40_28 双手闭手：通过 SG100 joint0 阈值 q>0.157；左手/右手命令首次非零均在 +3.414 s（0.0428/0.0429），首次越阈值均在 +3.505 s（0.2308，step 37），首个脉冲 +3.505–3.797 s 峰值 0.6349/0.6363；实际关节反馈首次越阈值均在 +3.630 s（0.1873/0.1872，step 38），首个脉冲 +3.630–4.091 s 峰值 0.5789/0.5794，后续最高 0.6450/0.6451；命令到反馈穿越滞后 0.125 s，左右对称。与 round9（n_action_steps=10 双手全程未闭合）不同，n_action_steps=40 执行到了闭手阶段且命令被实际执行，但首次闭手仍晚至 +3.5 s。
- round10 act40_28 抬箱核对（无持续离桌证据）：box1 最大抬升仅 +0.53 mm（+23.162 s，>0.5 mm 仅 0.015 s），但 state_box_1 在 +23.1264–23.1602 s 出现 lifted 标志 34 ms（当时 z 抬升约 0.19 mm），计分器据此给出 grasp 10；state_held1 全程从未为 true。box2 最大抬升 +50.8 mm（+23.170 s），>0.5 mm 持续 0.476 s、>5 mm 持续 0.416 s（+22.938–23.354 s），随后落回桌面高度并永久平移约 48.5 mm；state_box_2 从未出现 lifted 标志；state_held2 仅在 +11.81–12.01 s 短暂为 true（6 段合计 0.128 s，与隆起不重合），+22.89–23.37 s 隆起期间无 held。结论：即使触发 lifted（box1 瞬态 34 ms）也无持续离桌证据，grasp 10 不代表真实搬运成功；base_arrivals 0、place 0。
- round10 act40_28 分析图（公开小图）：[闭手命令/反馈与箱体高度](figures/fig_act40_28_hand_box.png)。
- round8 三局（seed 28，均为有效计分回合）：orig28、rad100_28、rad10_28 总分均为 0，base_arrivals 与 place 均为 0；无有效正分，因此未做 seed 28–32 配对验证，也未提交比赛官网。
- round9 act10_28：相对 orig28 仅修改 config.json 的 n_action_steps 100→10（权重与归一化统计不变，权重 SHA-256 与交接一致）；seed 28 为有效计分回合，总分 0（grasp 0、base_arrivals 0、place 0、time_penalty -20.0、over_sec 26.833 s，650 步）。
- round9 act10_28 闭手步号（离线重建完整 100 步，已用实录前 10 步校验 65/65 块：base 最大误差 1.0e-6 m/s、手裁剪后最大误差 5.8e-11；0 块仅近似、0 块无法复算）：按项目 SG100 判据（joint0，ratio 0.1，阈值 q>0.157，部署后处理同单位），65 块左右手首次到达闭手阈值均在第 22–36 步（chunk 0–5 为 36,35,30,26,23,23；chunk 6–64 全为 22，L/R 完全一致）；前 10 步达到 0/65，仅第 11–100 步达到 65/65，整块未达到 0/65，即 130/130 手-块全部落在第 10 步之后。结论：每 10 步重规划、只下发每块前 10 步（约 1.07 s），稳定截掉了约第 22 步（约 2.2 s）才开始的闭手阶段。
- round9 act10_28 底盘失配层：冻结后 /cmd_vel 仍有 0.045–0.063 m/s 小速度脉冲（61 个），Ruckig 参考仍非零，但 MPC 输出 /humanoid_wheel/optimizedInput_mrt 在 humanoidController_wheel_wbc.cpp:1264–1266 的逐轴硬死区（|vx|,|vy|<0.05 m/s、|wz|<0.05 rad/s → 0）之后仅剩 0.01288 m（1.12%）；最早与运动意图分叉的层是 MPC 输出层 optimizedInput_mrt，而非 /cmd_vel、Ruckig 参考或底盘接触；61 个脉冲中 59 个被死区归零，2 个越 0.05 的脉冲兑现合计 6.98 mm。
- round9 act10_28 分析图（公开小图）：[闭手首次到达步号](figures/fig_hand_close_steps.png)；[底盘逐层全回合对照](figures/fig_base_overview.png)；[冻结后越阈值与归零脉冲对照](figures/fig_base_zoom_freeze.png)。
- round8 orig28 实录分析：/cmd_vel 为体坐标，活跃底盘指令集中在 chunk 起点短脉冲（约 30.8 s 活跃）；指令积分远大于实际位移；箱体从未真正抬离桌面（grasp 20 来自瞬态 lifted 标志）；相机回合内约 3 Hz；ACT 动作队列约每 100 步才更新一次观测。
- round9 act10_28 中“把 n_action_steps 缩短到 10 就能让手更早闭合”的预期被该局结果证伪（手全程未闭合）；round10 将 n_action_steps 增至 40 后闭手阶段被执行，验证了执行步数截断这一方向。

## 4. 仍待验证的假设（不是结论）

- [待验证] 假设 E（待验证）：n_action_steps=40 下双手已能闭合并持续动作，但未能真正夹住/抬起箱体（box1 仅 34 ms lifted 标志、box2 仅 0.48 s 高度瞬态且无 held）；可能原因包括手部接近位置/姿态或指面接触不对，需后续遥测/接触分析验证。
- [待验证] 假设 D（待验证）：若小速度脉冲能越过 MPC 输出 0.05 硬死区（提高脉冲幅度/持续时间或调整死区相关部署参数），底盘位移可恢复；本轮保持死区参数未验证。

## 5. 当前阻塞

- 尚无任何有效正分回合（round10 act40_28 总分 0，仅有瞬态 lifted 带来的 grasp 10）；按交接约定，正分前不做 seed 28–32 配对验证、不提交比赛官网。
- round10 仅完成 seed 28 单回合；box1 lifted 标志的触发条件与 box2 高度瞬态的物理原因缺少接触力/抓取力遥测，头部相机画面中箱体不清晰，无法从录像直接判定箱体接触细节。
- 本轮约束：不重训、底盘死区保持现有参数、不提交官网；进一步仿真修复实验需用户确认。

## 6. 下一步

- round10 act40_28 结果、分析 CSV/结论/小图/视频已落盘到本机 round10 分析目录（不发布原始数据、日志、录像或权重）。
- 等待用户决定下一步排查/实验方向（例如闭手后的手部姿态与箱体接触、lifted 标志触发条件），均需新仿真回合且需用户确认。
- 在有有效正分回合前，不做 seed 28–32 配对验证，不向比赛官网提交。

## 7. 当前排查任务

- **编号**：`round10-act40_28-seed28`
- **主题**：round10 act40_28：复制 round9 act10 模型配置，仅将 config.json 的 n_action_steps 10→40，用原版权重/归一化统计跑 seed 28 单回合有效评测，并核对闭手命令/反馈与真实抬箱证据
- **状态**：已完成（本地结果与分析已落盘；进度页同步与 issue #1 回填见步骤 6–7）
- **步骤清单（已落盘进度）**：
  1. 读取 round9 act10_28 的脚本、模型配置、权重与结果结构，确定可复用流程 — 完成
  2. 创建候选 r10_act40：完整复制 r9 act10 模型目录，仅将 config.json n_action_steps 10→40，核对配置差异与权重 SHA-256 — 完成（仅 1 处差异；权重 SHA-256 一致；其余文件逐字节一致）
  3. 核对仿真环境/容器状态，按 round9 相同环境、初始化、650 步上限与计分规则启动 seed 28 单回合 — 完成（有效计分回合，finish_reason=reset，valid_rounds=1，init failed_attempts=0）
  4. 监控并保存日志、帧/录像与结果 — 完成（原始日志/CSV/帧保存在 Windows 本机；已生成 cam_h 录像与关键窗口 3 路视频）
  5. 分析左右手首次闭手命令/实际关节反馈、箱体高度轨迹/离桌持续时间/held/lifted、分项与频率 — 完成
  6. 将经检查的汇总数据写入 progress/windows 的 handoff/windows/STATUS.md 并推送 — 完成（本次同步提交）
  7. 推送完成后把提交链接回填到 GitHub issue #1 — 待执行
- **下一步动作**：推送 progress/windows 并在成功后把提交链接回填 GitHub issue #1

## 8. 附件

- [汇总表 handoff/windows/summary.csv](summary.csv)
- [结构化状态 handoff/windows/status.json](status.json)
- 仓库既有交接材料：[handoff/README.md](../README.md)；[handoff/results/](../results/)

---
生成时间：2026-12-28 18:12:45（北京时间 / UTC+8）。若需人工更新，请修改本机会话笔记后触发同步脚本；请勿直接在 GitHub 网页上改写本页后与本机同步脚本并发冲突。
