# OpenLET 5W 任务二 — Windows 实验进度

- 最近更新时间：**2026-12-29 10:37:22（北京时间 / UTC+8）**
- 同步分支：`progress/windows`；固定进度页：`handoff/windows/STATUS.md`
- 仓库：https://github.com/hkban99668-code/openlet-task2
- 自动生成说明：本页由 Windows 端同步脚本生成，只读取已落盘的汇总结果与本机维护的会话笔记；**不检查进程状态，不从“正在运行”推断实验结论**。
- 公开安全说明：仅发布经检查的 Markdown / 汇总 CSV / JSON / 小图；权重、原始日志、录像、ROS bag、凭据与私有路径均留在本机。

## 1. 最近有效计分回合

- **实验编号**：`R12-rad40_28_r12`（round12）
- **模型版本**：ACT-clean-100k + SG100 弧度缩放统计（n_action_steps=40；第 12 轮仅增加观测，策略/控制/死区/650 步/计分不变）
- **seed**：28；有效期数：1；状态：有效计分
- **总分**：0（grasp 0 / base_arrivals 0 / place 0 / time_penalty -20 / over_sec 20.261 s）
- **运行频率**：循环 10.03 Hz；推理均值 12.1 ms；记录相机频率 3.95 Hz
- **改动**：same r11_rad40 ACT clean 100k model + radian hand stats + n_action_steps=40; observation-only rerun (world poses/quats, finger cmd/feedback, box height, held/lifted, 3 cameras, timing-fix cleanup preserved)
- **备注**：valid; scoring 65.261s (over 20.261), 650 steps; first close cmd +3.524s/feedback +3.591s with fingertips 14-16cm above rim (closed in air, reopened by +4.58s); sustained close cmd 6.224s, contact window wall 8.28-8.35s: held2 3 pulses 0.055s total, lifted bit 0.021s at ~0 height, box2 max dz +0.319mm/dyaw -1.41deg, box1 shoved 9.8mm at ~12.4s, held1 never true; stable lift (>=5mm for >=0.5s) none; demo ep5 wrist-aligned within 1-2cm but r12 closes early/pre-full and retracts without holds/lift; repro round11 qualitatively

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
| R12-rad40_28_r12 | ACT-clean-100k + SG100 弧度缩放统计（n_action_steps=40；第 12 轮仅增加观测，策略/控制/死区/650 步/计分不变） | 28 | 1 | 0 | 0 | 0 | 0 | -20 | 20.261 | 10.03 | 12.1 | 3.95 | 有效计分 |

## 2. 未完成 / 无效回合（不计入分数）

| 实验编号 | 模型版本 | seed | 状态 | 原因 |
|---|---|---|---|---|
| R9-act10_28-aborted | ACT-clean-100k（原版权重/统计，仅 n_action_steps=10） | 28 | 未完成/无效（不计入） | 运行中主机休眠约 11 小时，评测墙钟超时，valid_rounds=0，已归档并排除；随后重跑得到有效回合 R9-act10_28。 |

## 3. 已验证的结论

- Issue #3 round12 rad40_28_r12（seed 28，模型/权重/配置与第 11 轮相同，仅增加观测）：有效计分，valid_rounds=1，finish_reason=reset，650 步；官方总分 0（grasp 0、base_arrivals 0、place 0、time_penalty -20.0、over_sec 20.261）→ 计分耗时 65.261 s；动作循环 650 步平均 0.09971 s（10.03 Hz），推理均值 12.10 ms，env step 均值 87.60 ms；hand_cmd 10.027 Hz、hand_state 388.9 Hz、eef_fk 22.76 Hz、MuJoCo 位姿 398.9 Hz、三路相机回合内各 3.95 Hz；初始化等待 69.044 s、结算后 R3GC 3.079 s。
- Issue #3 round12 观测与预检：修复录制启动脚本路径编码问题后预检通过（三路相机各 66 帧、4.42 Hz、时间戳单调、无坏帧；姿态四元数单位、MuJoCo 话题 header 为模拟时间）；正式局录制器三路 257 帧/路、双腕与两箱世界位姿含四元数、手指指令 650 条与反馈 70203 条、held/lifted 标志与腕部 FT 均落盘；录像/CSV 由独立进程异步写盘，评测主循环未加同步图像写盘；结算后清理保留在官方 reset 之后。
- Issue #3 时钟对齐：MuJoCo 话题 header 为模拟时间且与墙钟非 1:1（整段偏移约 18.5→40.8 s），观察回调另有排队延迟；用 eef_fk 关节 FK 对录得双腕世界位姿做 1.5 s 滑动拟合，仅在手臂运动窗口可靠：wall 7.5–9.5 s delta≈−25.01…−25.36 s（夹持窗口取 T0=EV−25.20 s，残差 RMS 0.9–3.8 cm，不确定性约 ±0.1–0.2 s），wall 11.5–13.0 s delta≈−26.15…−26.37 s；相机 capture 时间（frame 409 8.103 s 手在绿箱沿、410 8.354 s 绿箱偏转）与 box2 模拟事件 8.15–8.47 s 一致。首次闭手处于静止悬空段，墙钟→模拟时间不可唯一反解，只用墙钟与姿态几何说明。
- Issue #3 round12 首次闭手（未到位就闭手）：hand_cmd 首个非零 wall +3.524 s、满屈曲 +3.920 s；反馈 >0.05 起 +3.591 s、峰值 0.963 @+3.93 s、+4.578 s 前回落近开；此时腕在 box2 局部约 (−0.19,+0.10,+0.38) m（高于箱沿约 0.26 m），四指指尖中心局部 z≈0.26–0.30 m，高于箱沿 0.14–0.16 m（在空气中闭合后松开）。
- Issue #3 round12 持续闭手与接触（碰到箱但没有形成夹持且未执行抬升）：第 2 次闭手指令 +6.224 s 起、+7.52 s 已达满屈曲（下降前就握死）；手 wall 7.41 s 开始下探，sim_rel 8.30–8.42 腕到 box2 局部 L(−0.20,+0.10,+0.21)、R(−0.19,−0.31,+0.23) m，与原始示范夹持腕位相差约 1–2 cm；但左手四指只进入绿箱 +y 内壁侧（z≈0.08 m，箱沿下 3–4 cm），右手仅拇指贴在 −y 沿口角，食指/中指/小指在箱外；box2 仅被下压 0.082 mm、最大升高 +0.319 mm、偏航 −1.412°、水平最大 5.18 mm（最终 (0.65,0.31) mm）；held2 仅 3 段回调脉冲共约 0.055 s（wall 8.283–8.351），score2 lifted 位仅 1 个约 0.021 s 样本（8.370–8.391）后回到 table_support=8；手 8.33 s 触底后立即回撤、8.59 s 回到腕高 >0.95 m，无停留与抬升；腕部 FT 基线中位 21.4/22.0 N，全局峰值 66.3/76.7 N 在 sim_rel 5.16（闭手转身、手在空气中），接触窗口均值 32.2/26.4 N（最大 54.2/40.0 N）仅作辅助。
- Issue #3 round12 第二次下探：wall ≈12.1–12.7 s（模拟 sim_rel 11.23–11.29，录像 frame 425–427 capture 12.14/12.37/12.66 s）双手再伸入两箱；左手再入绿箱无推动，右手中指/小指进入蓝箱 box1 开口 +y 内侧、拇指/食指在箱外，box1 被推 dx +1.724 mm、dy −9.807 mm、偏航 +0.274°、最大升高 +0.358 mm、最大水平 9.96 mm；held1 全程 false、score1 复位后恒为 8（table_support），无抬起。
- Issue #3 round12 稳定抬箱诊断：box1 最大升高 +0.358 mm、最小 −0.107 mm；box2 最大升高 +0.319 mm、最小 −0.082 mm；按 ≥5 mm 连续 ≥0.5 s 口径两箱均 0 段（≥1 mm 也 0 段）；held/lifted 与高度重合单列：box2 held 约 0.055 s / lifted 位约 0.021 s 且两者回调时间不重叠、对应箱高仅 ≤0.3 mm，box1 无 held/lifted；结论不是夹住后滑落，而是没有形成可持续夹持也没有执行抬升，与官方 grasp=0 一致。
- Issue #3 与原始示范 r6 episode 5 箱体坐标对齐：示范仅含 36 维关节 state 与 39 维 action（10 Hz）及头部相机视频，无箱体/世界/底盘位姿与腕部视频，示范 FK 采用 r12 夹持底盘位姿 (0.0226,0.1347,0) 作为近似（底盘位置约 1–2 cm 不确定度）；示范 t=3.7 手指开始闭合、t=4.1 达基线构型、t=4.9–5.2 到夹持腕位 box2 局部 L(−0.190,+0.093,+0.216)、R(−0.189,−0.300,+0.215) m、t=5.4–5.8 到位后继续收紧（拇指 j1 0.64→1.34、食指 j1 −0.64→0）、t=5.2–6.0 在夹持高度停留约 0.8 s、t≈6.0–7.0 平滑抬升 +0.17 m 并保持收紧至 t≈12.9；r12 腕部到达位置与示范差 1–2 cm（基本复现），差异在 r12 闭手过早且下降前已满屈曲、无到位后收紧、触底即回撤、无抬升；该失败形态与第 11 轮同 seed 同配置定性一致（第 11 轮首闭手指令 +3.659 s/反馈 +3.827 s，held2 8.367–8.434 s，lifted2 8.447–8.542 s，box1/box2 升高 ≤0.77/0.63 mm，官方 grasp 10、score 0）。
- Issue #3 接触接口缺项：arm_collision/info 无发布者；无单手/单箱接触标志与接触箱体身份（仅双手 AND 的 bimanual_grasped 锁存位）；无接触点/接触 geom/法向/穿透深度；无箱-桌支撑力（仅 scoring_state table_support 位，约 20 ms 模拟时间更新）；无单指力（仅腕部 FT，含重力/臂负载）；bimanual_grasped 无 header 时间戳且为锁存消息，脉冲时长为回调墙钟。上述缺项已明确记入报告；未用模型参数改动凑结果。
- Issue #3 约束遵守：本轮仅增加观测，未重训、未改策略/控制/底盘死区/650 步上限/计分，未修改官方仿真镜像或评分逻辑；有效正分未出现，因此未扩大种子（seed 28–32 配对验证未做），未提交比赛官网；公开汇总已脱敏（无本机路径、凭据、原始录像/权重）。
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

- [待验证] 假设 E 更新（第 12 轮证据支持）：rad40 策略在 seed 28 上并非接近失败（腕部到达夹持位与示范差 1–2 cm），而是手指时序先于到位（下降前已达满屈曲）且缺少到位后收紧，触箱后未停留/未抬升即回撤；接触仅 0.055 s 双手标志与 <0.4 mm 箱高，不能形成夹持。改变闭手时序/构型或接触后保持抬升需修改策略/训练数据，本轮按约束未做。
- [待验证] 假设 D（待验证）：若小速度脉冲能越过 MPC 输出 0.05 硬死区（提高脉冲幅度/持续时间或调整死区相关部署参数），底盘位移可恢复；本轮保持死区参数未验证。rad40_28 中较大底盘指令下实际行驶 2.69 m；round12 底盘路径 1.677 m、终点 (−1.141,0.224) m、终偏航 −164.2°，官方 base_arrivals 仍为 0。

## 5. 当前阻塞

- 仍无任何有效正分回合（round12 官方总分 0，无稳定抬箱）；按交接约定，正分前不做 seed 28–32 扩展验证、不提交比赛官网。
- 模拟器只读接触接口存在缺项（见已验证结论）：无法直接测量单指/单箱接触点与接触力、箱-桌支撑力；只能由 held/lifted 标志、箱体位姿、腕部 FT、FK 几何与录像间接推断。
- 原始示范集（r6 episode 5）无箱体/世界/底盘位姿与腕部视频，箱体坐标对比依赖底盘位姿假设，手指-内壁精确接触关系无法确证。
- 本轮约束：不重训、策略/控制/死区/650 步/计分保持不变、不提交官网；进一步仿真实验需用户确认。

## 6. 下一步

- Issue #3 产物（第 12 轮观测、时钟标定、闭手/接触/抬箱分析、示范对齐、脱敏汇总）已落盘本机；原始日志、录像、权重与私有路径不公开。
- 原因定位结论：首次闭手=未到位就闭手；主失败=碰到箱但没有形成夹持且未执行抬升；与第 11 轮定性复现。下一步若继续仿真，需用户确认方向（例如针对闭手时序/构型与触后保持抬升的策略/数据层面研究；在不改官方镜像与计分前提下补充接触观测）。
- 在有有效正分回合前，不做 seed 28–32 扩展验证，不向比赛官网提交。

## 7. 当前排查任务

- **编号**：`issue3-r12-close-grasp-observation-seed28`
- **主题**：Issue #3：第 12 轮 seed 28 仅增加观测，定位 ACT 闭手后未稳定抬箱的原因（首次闭手/约 +8.4 s 窗口、接触与抬升事件、箱体坐标示范对齐、稳定抬箱诊断）
- **状态**：已完成（有效结果已同步；官方总分 0，无稳定抬箱；未重训、未改参数、未扩大种子、未提交官网）
- **步骤清单（已落盘进度）**：
  1. 读取 Issue #3 原文、round11 既有结果和源码，标出首次闭手及约 +8.4 s 持握/抬升窗口，确认现有相机、位姿、接触观测能力与缺口 — 完成
  2. 修复录制启动脚本路径编码问题，做采集预检，确认三路相机帧、时间戳、双腕/箱体位姿（含四元数）、手指指令反馈、箱高、held/lifted 同步落盘且不占用评测主循环 — 完成（预检 3 路各 66 帧 4.42 Hz、四元数与模拟时间戳正常、无坏帧）
  3. 用第 11 轮配置（ACT clean 100k + SG100 弧度统计 + 40 步 + 结算后清理）运行一局 seed 28 新回合，只增加观测，不改策略、控制、底盘死区、650 步上限和官方计分 — 完成（官方总分 0，计分 65.261 s，650 步）
  4. 分析新回合首次闭手及所有持握/抬升事件，结合接触/箱体姿态/录像判断未稳定抬箱原因，并与原始示范在箱体坐标中对齐比较 — 完成（分类：首闭手=未到位就闭手；主失败=碰到箱未形成夹持且未执行抬升）
  5. 汇总官方分数、计分耗时、控制频率、稳定抬箱诊断（≥5 mm 连续 ≥0.5 s）和持握-高度重合，写出本机分析文件 — 完成
  6. 同步脱敏汇总到 progress/windows 的 handoff/windows/STATUS.md 并推送，核对远端提交 — 完成
  7. 回填 Issue #3 评论（含提交链接），汇报产物和关键数字 — 完成
- **下一步动作**：本轮已完成；仍无有效正分，等待用户决定下一步方向（未做种子扩展与官网提交）

## 8. 附件

- [汇总表 handoff/windows/summary.csv](summary.csv)
- [结构化状态 handoff/windows/status.json](status.json)
- 仓库既有交接材料：[handoff/README.md](../README.md)；[handoff/results/](../results/)

---
生成时间：2026-12-29 10:37:22（北京时间 / UTC+8）。若需人工更新，请修改本机会话笔记后触发同步脚本；请勿直接在 GitHub 网页上改写本页后与本机同步脚本并发冲突。
