# 第 15 轮 · Windows · issue #6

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
