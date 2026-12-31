# 第 17 轮 · A 与 B 的独立包复验

[Issue #6 本轮要求](https://github.com/hkban99668-code/openlet-task2/issues/6#issuecomment-8254447312) · [既有五组配对](../round15/PAIRS.md) · [已排除的 C](../round16/STATUS.md)

## 20:58 两份 ZIP 已核对 Windows 副本

交接目录为 `D:/openlet_eval/r15_work/handoff/`。用户在最终选定后自行通过 UU 取回。未公开运行包，Windows 不提交官网。

|组|文件名|字节|SHA-256|
|---|---|---:|---|
|A 已验收|shenzhi01_task2-v1.1.2.zip|5,655,047,809|`f1627c38f20d5a6ac711b467829c22168db5962500a53527cecc6c28ff80ab8e`|
|B 候选|shenzhi01_task2-v1.2-rc1.zip|5,655,053,441|`4625a83aa243cef4c8efbe1b25792ebf3e07f6a5d59101ad5d0d6dae117fa2f8`|

- A 镜像 ID 为 `sha256:b357d14684070039194501896e898d78e76caf9e5195ae02e688a08c5a87a685`。B 镜像 ID 为 `sha256:7026b6b6ec24805e26c0734bdfacd2c3be0297b48d9fb99c7c94c2688c3d9708`，OCI config digest 为 `sha256:8cef363b95f392731f35484933c2d9ad62991fdbe9382205d0c8b5785315ba86`。单独保护两个镜像标签。每次从相应 ZIP 解出的 image.tar 运行启动脚本，在启动菜单前比对实际容器镜像 ID。
- 构建使用 [第 15 轮 build.py](../round15/build.py) 与 [B 手部转换](../round15/rad/reflex.py)，从原始已验收镜像的独立标签构建。保留 A 的日志兼容修复和菜单入口，仅手部状态 22 维除以 1.57、手部动作 22 维乘以 1.57。不叠加统计变换或 C。打包器及启动器与 main d87018e 的 Git 对象逐字节相等。打包器 SHA-256 为 `12acd2466438bbb63f97cada540eddb6068e08ac8abf3dd454db197ee633bf43`，启动器为 `134bea0726279841efcbf8d2cffb0d18578ccbd8ea5620ddb434b800ff382f9a`。
- B 归档仅有 image.tar 和 run_with_gpu.sh，低于 40 GB。完整读取验证 ZIP CRC、OCI index、manifest、配置与 5 层 blob 的摘要和大小。启动脚本与原件相同，bash -n 通过。

## 新配对判定口径

按 B33、A33、A34、B34 顺序，均从各自独立包走菜单 3。每局只覆盖 eval_episodes=1 及种子两项，观察器、隔离显示器和入口相同。无并行打包。旧的 28–32 分开报告。只有 B 完整通过验收、新配对均分高于 A，且有新增稳定搬运证据，才优先推荐 B。

[离线诊断代码](contacts17.py)沿用第 15 轮的同箱双手接触和箱底同时升高至少 5 mm 的连续交集。达到 0.5 仿真秒时记下首次达标时间，再按同箱评分位 2、4 首次观测时刻检查达标、到达、放置顺序。事件 CSV 给出自首条手部指令起的墙钟秒和从 0 起的步号。空白代表未观察到该事件。仅作事后诊断，未改变官方计分。复现时在有本地观测的目录执行 `python3 contacts17.py 回合名`。

## 21:01 B 归档与 GPU 自检通过，待独立菜单结算

[验收日志摘录](B-accept.txt) · [A 文件哈希](A-source.txt) · [B 文件哈希](B-source.txt)

- 移除本次构建的默认标签后，从最终 ZIP 解出的 image.tar 洁净重载。镜像名 shenzhi01_task2:latest，linux/amd64，ENTRYPOINT 为 /ros_entrypoint.sh，CMD 为 bash。5 层 diff ID 与归档配置一致。验证自有失效容器替换、无终端保活、伪终端 Bash exec 和 run。容器直接调用和 exec 的 python 与 python3 都为 3.12.16，官方部署脚本帮助正常。
- 两版抽查的菜单、ROS 兼容修复、部署配置、ACT 100k 权重、配置、归一化与反归一化散列相同。仅有预期的 sim_auto_test.py 与 reflex.py 差异，B 两文件与第 15 轮实测代码逐字节一致。包内为 5W、100 回合、每回合最多 650 步，动作块 100。CUDA 实推返回 `BOOT_OK CUDA NVIDIA GeForce RTX 4060 Ti torch.Size([1, 39])`，所有输出有限。

## 21:12 B · seed 33

[结算](metrics/b33-average.json) · [指标](metrics/b33.json) · [事件](metrics/b33-events.csv) · [菜单与控制日志](metrics/b33-evidence.txt)

运行镜像 `sha256:7026b6b6ec24805e26c0734bdfacd2c3be0297b48d9fb99c7c94c2688c3d9708`，挂载数 0，ROS 环境通过，菜单 3 启动 1.439 s，5 秒时子进程正常。启动失败 0 次，失败尝试不计分。种子核对一致，有效 1 局，650 步、650 条手部指令。抓取 0，到达 0，放置 0，超时 -20.0，总分 **0**。墙钟 3.257 Hz，仿真时标 6.126 Hz。末指令至结算 91.085 墙钟秒。

|箱|连续双手接触 s|最大升高 mm|最长交集 s|起止步|达到 0.5 s 步|到达步|放置步|同箱依次完成|
|---|---:|---:|---:|---:|---:|---:|---:|---|
|1|0|0.0|0.0|—|—|—|—|否|
|2|0|0.0|0.0|—|—|—|—|否|

**B 独立 ZIP 已通过全部运行验收。** 包选择仍需比较新增配对结果。
