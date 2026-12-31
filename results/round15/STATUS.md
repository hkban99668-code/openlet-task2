# 第 15 轮 · Windows · issue #6

[配对分差、放置数与双手持续抬升](PAIRS.md)随每次结算更新，含逐箱起止步与最高点接触状态。

2026-12-31 17:49 北京时间。开工时远端 main 248cea9、progress/windows 5eb6861，与本地一致。核对第 8–14 轮。此前缩短 chunk、修改手部量纲、延长闭手等尚无可复现的正分。第 14 轮使用真值的诊断样本同箱连续夹持约 0.085 s，得分分项 20 / 0 / 0 / −20，总分 0。该诊断路径不用于本轮候选。

- [v1.1 原包 GPU 验收](../package-v1.1/windows-rtx5060.md)已通过。Windows 仅做本地实验和验收，不提交官网。
- 官方 0.6.1 GPU 环境，原版对照先跑 seed 28。第一次初始化左臂 IK 误差 0.0322 m > 0.0300 m，未计分，官方初始化自动重试成功。后续仅接受实际种子一致、已计分的回合。

## 17:58 运行入口阻塞

原包两次尚未进入动作循环，排除，详见[栈与复现](../package-v1.1/windows-rtx5060.md)。在相同镜像上只读挂载日志兼容修正，原权重、控制、物理和评分不变。下文如称“原策略”均单列此兼容前提，未修复的原包无有效成绩。Mac 菜单修正与这一问题分开验证。

## 18:08 第一局有效结算及回退包进度

- [orig28](metrics/orig28.json) 只挂载临时日志兼容修复，使用 0.6.1 GPU 环境和 v1.1 策略，650/650 步、650 条 SG100 控制、有效 1 局、种子 28。抓取 / 到达 / 放置 / 超时为 0 / 0 / 0 / −20，最终 0。两箱连续双手夹持均为 0，最大上升均小于 0.01 mm。墙钟 2.93 Hz、按底盘消息仿真时标约 8.49 Hz。构建与仿真并行，速度仅作本机实测。
- 原始末端日志节选（北京时间）如下。平均每步 0.341 s；末步至官方结算约 120 s，有三路视频保存开销。未提前终止计分，未改变时限或物理。

```text
18:05:22,994 Step 649: Executing action
18:05:23,264 average step time: 0.341s
18:07:22,287 Episode 1 completed with return code: 0
model entry: task 2 seed 28 score=0 reason=reset components={'grasp': 0, 'base_arrivals': 0, 'place': 0, 'time_penalty': -20.0, 'over_sec': 296.523}
18:07:23,352 任务 auto_test 执行完成
```

- 事后诊断，第 18 个控制样本时底盘 y 已约 0.302 m，目标箱中心 y 约 0.232 m。第 50 步手基座相对该箱 y 约 +0.259 / −0.128 m，箱侧壁中线为 ±0.210 m。第 56 步拇指目标 1.335，第 60 步双臂抬升而箱底仍在 0.600 m。优先排查靠近时横移偏差和闭合量纲。仿真真值只用于离线分析。
- v1.1.1 本机文件 shenzhi01_task2.zip，5,655,043,201 字节，SHA-256 `c86626cc01e74f590503cbf82e7214eafc98f776546870be4a2bc540dcfddc2a`。根目录、CRC、OCI 四层校验通过，前 3 层与 v1.1 一致，新增层仅 eval.py，菜单 3 指向 auto_test，未包含 ROS 日志修复。
- 根据评论 8250790582，用 [build.py](build.py) 将 RospyLogger.findCaller 绑定到 logging.Logger.findCaller，仅修改项目 logging_utils.py。独立镜像日志测试得到 LOG_OK，使用 main d87018e 的 package_task2.py 和 run_with_gpu.sh 导出 v1.1.2。尚待从 ZIP 洁净加载、菜单 3 实测及计分。手部量纲对照另跑，不进回退包。

## 18:30 已读评论 8251335248，独立包正在菜单 3 闭环验证

v1.1.1 实际从 shenzhi01_task2.zip 加载为 a6169c08981c，完整哈希与 Mac 一致。隔离运行原 auto_test 入口，95 s 超时栈为 script_auto_test.py:209 → logging._log → roslogging.py:67 findCaller。按评论 8250790582 停止复验，不交付该版。

### v1.1.2 回退包

- 归档通过。shenzhi01_task2-v1.1.2.zip，5,655,047,809 B。WSL 与 Windows 暂存副本两次 SHA-256 均为 `f1627c38f20d5a6ac711b467829c22168db5962500a53527cecc6c28ff80ab8e`。仅 image.tar、run_with_gpu.sh，CRC、bash -n、脚本与 d87018e 原件比对通过。
- 洁净重载通过。删除本次导出的标签及末层，再从 ZIP 解出的 tar 由默认脚本加载。manifest / Docker ID `sha256:b357d14684070039194501896e898d78e76caf9e5195ae02e688a08c5a87a685`，config `sha256:f78e88d072dcbb9935f2f1f60de9a0e476969a8bb1105800b41a22d1b8607879`。五层 blob 与解压 diffID 均核对。shenzhi01_task2:latest，linux/amd64，ENTRYPOINT ["/ros_entrypoint.sh"]，CMD ["bash"]。
- 启动器通过。缺镜像、清理自有失效容器、无终端保活、已有标签再次 load、伪终端 Bash exec 和 run 都实测。输出 STALE_CLEARED_DETACHED_ALIVE、DIFFIDS_OK、BASH_EXEC_OK、BASH_RUN_OK。无同名容器时用伪终端缺省启动再次检查，进程保持在线，ROS_MASTER_URI 与 ROS_IP 均核对为本机回环。
- GPU 通过。docker run、exec 直接调用 python 和 python3 都为 3.12.16，部署帮助通过，5w / 100 / 650 和原 ACT 100k 权重摘要均与原审计一致。原始 ROS 系统文件 SHA-256 仍为 `63d4d0056b5bd57b903e996c14434e727c004da08288443ae9a7c2f60aa3164d`，原 sim_auto_test.py 仍为 `b9edb255ba93c99b90ad47d15f55373f213bf2aa26132448c302e685aff9d483`。输出 `BOOT_OK CUDA NVIDIA GeForce RTX 4060 Ti torch.Size([1, 39])`。
- 菜单启动通过，完整结算待回填。docker exec -i 运行 bash -c 'python kuavo_deploy/eval.py'，送入 3 并保持标准输入。1.618 s 内出现「任务已启动」，5 s 后仍见 script_auto_test.py --task auto_test 进程。仅将运行容器中的 eval_episodes 从 100 改为 1；没有外挂策略或补丁。首次初始化左臂 IK 0.0341 m 超限，自动重试通过。**未结算前不标可交接**。

### 手部单位单项对照

|运行|分项 抓取/到达/放置/扣时|总分|同箱最长夹持 s|箱 2 最大上升 mm|连续高于起点 50 mm 的最长时间 s|墙钟 Hz|仿真 Hz|末指令至计分 s|
|---|---|---:|---:|---:|---:|---:|---:|---:|
|[orig28](metrics/orig28-average.json)|0/0/0/−20|0|0|0|0|2.933|8.493|120.292|
|[rad28](metrics/rad28-average.json)|20/20/15/−20|35|0.326|106.57|3.687|2.907|8.985|119.562|

两局均为同一 ACT 权重、100 步 chunk、650 步。原版仅临时修复日志，rad28 使用项目内日志修复和[手部单位转换](rad/reflex.py)。包内两份归一化权重 SHA 起始均为 75b36068，匹配原始训练量纲。每侧 7 维臂、11 维手，动作末尾 vx/vy/vyaw。预处理前只将 7:18、25:36 的状态除以 1.57，反归一化后仅对应输出乘以 1.57，臂和底盘不改。日志 Executing action 在转换前打印，实际下发以 SG100 topic 为准。前两次探索有镜像打包与验收并行，配对阶段避免同机打包。

[原策略事件明细](metrics/orig28-phases.csv)和[单位修正事件明细](metrics/rad28-phases.csv)逐手列出指令与传感器弧度。下探取双肘目标首次大于 −1.30 rad，闭手取双拇指目标均达 1.8 rad，抬臂取双肘从峰值回撤 0.10 rad。原策略始终未达闭合阈值，借同一模型输出阶段对照。wall_dy_mm 是手基座相对箱 2 局部左右侧壁中心线 ±210 mm 的有符号横向差，不是指尖距离。三阶段为步 40、55、56。

- 原策略两手偏差分别为 +45.8/+83.3、+44.9/+81.7、+42.4/+81.1 mm。底盘在首次下探时多移 +70.7 mm。抬臂时拇指反馈仅 1.15/1.15 rad。
- 修正后为 +26.1/+63.5、+19.2/+63.7、+17.6/+60.7 mm，底盘仍多移 +50.9 mm。抬臂时拇指目标均 2.094 rad，实际约 1.54/1.80 rad。闭合尚未稳定就开始抬臂。箱 2 出现 45 段断续双手接触，连续最长约 0.326 s，双手接触期间最高只升 13.5 mm，随后箱体倾斜。在传送带上完成一箱放置。箱 1 最多升 1.63 mm、无持续双手接触。官方抓取分为 20，不能据此认定两箱均稳定抓举。
- 仿真源码仅在双手正压力接触状态变化时发布 held，按从真到假的时长计算，经底盘消息插值映射到仿真时间。时间基准和阈值见 [metrics.py](metrics.py)、[phase.py](phase.py)。仿真真值严格限于离线，尚待配对排除时序和横向偏差的影响。

## 18:37 m112s28 · seed 28

[官方结算](metrics/m112s28-average.json) · [指标](metrics/m112s28.json) · [双臂事件](metrics/m112s28-phases.csv)

有效 1 局，650 步 / 650 条手部指令。抓取 20，到达 20，放置 15，时间扣分 -20.0，合计 **35**。墙钟 2.725 Hz，仿真时标 6.053 Hz，末指令至结算 107.897 s。箱 1 / 2 最长连续双手接触 0.0325 / 0 s，最大上升 66.01 / 1536.53 mm，连续升高至少 50 mm 的最长时长 0.1192 / 21.8768 s。

**v1.1.2 独立包已通过验收，可交接。** Windows 文件 `D:/shenzhi01_task2-v1.1.2.zip`，5,655,047,809 字节，SHA-256 `f1627c38f20d5a6ac711b467829c22168db5962500a53527cecc6c28ff80ab8e`。从最终 ZIP 重载后的同一镜像独立运行。菜单 3 启动时间 1.618 s，5 秒检查子进程通过，实际控制并结算。Windows 未操作官网。

```text
2026-12-31 18:31:28,898 - 🧠 MODEL | INFO: Step 0: Executing action [-4.1476792e-01  2.0105155e-01 -5.1877785e-01
2026-12-31 18:35:14,647 - 🧠 MODEL | INFO: Step 649: Executing action [-4.06568676e-01  1.93274170e-01 -5.0371855
2026-12-31 18:35:14,970 - 🧠 MODEL | INFO: average step time: 0.367s
2026-12-31 18:37:01,872 - 🦾 ROBOT | INFO: Episode 1 completed with return code: 0
2026-12-31 18:37:02,592 - 🦾 ROBOT | INFO: 任务 auto_test 执行完成
model entry: task 2 seed 28 score=35 reason=reset
```

## 18:41 训练契约和计分复核

[相机、时序、单位与复现步骤](CONTRACT.md)已补齐。独立包 m112s28 与 rad28 同得 35 分，前者箱 2 的放置出现在约步 545，无双手连续夹持证据。后者约步 100 放置。配对复核以独立包 m112s28 作 seed 28 基准，保留临时修复 orig28 作重复性记录，不选最低分作主基线。29–32 双方使用独立 v1.1.2 的同一镜像、相同的直接 auto_test 入口，交错顺序，保持监测和配置一致。正在运行 base29。

## 18:47 base29 · seed 29

[官方结算](metrics/base29-average.json) · [指标](metrics/base29.json) · [双臂事件](metrics/base29-phases.csv)

有效 1 局，650 步 / 650 条手部指令。抓取 0，到达 0，放置 0，时间扣分 -20.0，合计 **0**。墙钟 3.003 Hz，仿真时标 6.346 Hz，末指令至结算 76.335 s。箱 1 / 2 最长连续双手接触 0 / 0 s，最大上升 0.09 / 0.0 mm，连续升高至少 50 mm 的最长时长 0 / 0 s。

原策略，同一日志兼容层、ACT 100k、chunk 100、650 步上限，未与镜像导出并行。

## 18:56 rad29 · seed 29

[官方结算](metrics/rad29-average.json) · [指标](metrics/rad29.json) · [双臂事件](metrics/rad29-phases.csv)

有效 1 局，650 步 / 650 条手部指令。抓取 20，到达 20，放置 15，时间扣分 -20.0，合计 **35**。墙钟 3.584 Hz，仿真时标 6.017 Hz，末指令至结算 87.848 s。箱 1 / 2 最长连续双手接触 0 / 0.3405 s，最大上升 1.63 / 130.98 mm，连续升高至少 50 mm 的最长时长 0 / 5.5657 s。

仅手部单位修正，同一日志兼容层、ACT 100k、chunk 100、650 步上限，未与镜像导出并行。

## 18:59 持续抬升复核

按 [#8251850256](https://github.com/hkban99668-code/openlet-task2/issues/6#issuecomment-8251850256) 增补[逐箱交集与配对表](PAIRS.md)。28 两版同为 35 分，29 原策略 0 分、单位修正 35 分，修正后多一次计分放置。29 修正版箱 2 最长交集约 0.075 仿真秒（步 59），峰值在步 70，已失去双手接触。28–29 两版均无箱体达 0.5 秒，现阶段不据此选为 v1.2。按原顺序继续 30–32。
