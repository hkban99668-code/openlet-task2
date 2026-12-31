# package v1.1 Windows RTX 5060 验收记录（阻塞：本机未找到 ZIP）

- 日期：2026-12-31
- 验收依据：main 分支 `248cea9` 的 `handoff/windows/package-v1.1-rtx5060.md` 与 `handoff/windows/audit-v1.1-gpu.sh`
- 结论：**未通过（阻塞，等待传包）**。第 1 步环境检查通过；第 2 步查找 `ACT-5W-task2-v1.1.zip` 失败，后续步骤均未执行，无 `BOOT_OK CUDA` 输出，无任何通过项。

## 期望值（来自验收说明与脚本）
- ZIP：`ACT-5W-task2-v1.1.zip`，期望 SHA-256 `1d56d206ba0a3751aceeabf58020163fd97e31b9d8832bf2e6ec1d66feffd5b9`；成员仅 `image.tar` 与 `run_with_gpu.sh`
- 镜像：`shenzhi01_task2:latest`，期望 ID `sha256:90817bb55b279e31d6f1283e369f8133d52917d05097c7ec5c82bc08a95e6873`；`linux/amd64`，ENTRYPOINT `["/ros_entrypoint.sh"]`，CMD `["bash"]`
- 容器名：`shenzhi01_task2_5w`（应无现有同名容器）
- 审计脚本内原 ACT 权重校验值：`6f25516e443d42a8f4a7e6273dd829ea39655dd839a6270892ed1083032c969b`；配置要求 `platform_type=5w`、`eval_episodes=100`、`max_episode_steps=650`

## 第 1 步：环境检查 — 通过（两点需说明）
- Docker：WSL2 `Ubuntu-24.04` 内 Docker CE 可用（非 Docker Desktop），client/server 29.10.2，存储驱动 overlayfs，cgroup systemd，`docker info` 中存在 `nvidia` 运行时。
- GPU：`nvidia-smi` 显示 **NVIDIA GeForce RTX 4060 Ti，驱动 610.88，8188 MiB**（Windows 设备管理器同样为 RTX 4060 Ti）。
  - ⚠ 验收说明标题为 RTX 5060，本机实际不是 RTX 5060。若必须在 RTX 5060 主机上做 GPU 终验，需要在对应主机执行本流程。
- 磁盘：WSL 根文件系统 / Docker 数据目录可用 861 GB；Windows D 盘可用约 39 GB（解包 `image.tar` 加 `docker load` 空间上可行，但 D 盘偏紧）。
- 现有容器：`kuavo-r4`（Exited）、`kuavo-eval`（Exited）、`kuavo-mpc-wbc`（Exited）；**不存在** `shenzhi01_task2_5w`。
- 现有镜像：仅 `kuavo_opensource_mpc_wbc_img:0.6.1-gpu`（11 GB）；**不存在** `shenzhi01_task2:latest`。

## 第 2 步：查找 ZIP — 首个错误
- 错误：`ACT-5W-task2-v1.1.zip` 在本机未找到（查找时间 2026-12-31）。
- 实际查找位置：
  - Windows 用户目录：下载、桌面、文档、OneDrive、微信接收目录、Quark 云盘目录，按文件名 `ACT-5W*` 与 `*task2-v1*` 查找，0 命中；另按近两日修改且 >100 MB 的文件扫描，0 命中。
  - Windows D 盘：根目录、openlet 评测/工作目录、迅雷下载、临时目录；用户目录与 D 盘全盘文件名扫描 `ACT-5W*`，0 命中。
  - WSL：用户目录、临时目录、验收工作目录按 `*ACT-5W*`、`*v1.1*` 查找，0 命中。
  - 近两日修改的 >100 MB 文件（C 盘用户目录与 D 盘，排除系统/游戏/虚拟磁盘/临时缓存目录）：0 命中。
- 已准备：WSL 验收目录已建立，放入 main `248cea9` 的 `audit-v1.1-gpu.sh` 与说明中的 `run-audit.sh`，两个脚本 `bash -n` 通过；等待 ZIP 放入后执行。

## 未执行步骤（因缺 ZIP）
- 第 3 步：ZIP SHA-256 校验、`unzip -t`、成员清单校验、`docker load`、镜像 ID 与 Entrypoint/Cmd 核对、`run_with_gpu.sh` 下 `python -V`、`python3 -V`、`script_auto_test.py --help` 实测。
- 第 4 步：`audit-v1.1-gpu.sh`（CUDA 可用性、配置核对、原 ACT 权重哈希、`load_native_policy_bundle`、单步推理输出 `BOOT_OK CUDA`）。
- 本次未运行任何仿真回合、未重训、未提交官网。

## 下一步
- 请把 `ACT-5W-task2-v1.1.zip` 传到本机并告知路径（若仍留在网盘或另一台机器，需先下载/拷贝到本机）。
- 同时确认终验是否必须在 RTX 5060 上完成；本机 GPU 为 RTX 4060 Ti。若在本机继续，ZIP 到位后按说明重跑 `run-audit.sh`，把完整日志与 `BOOT_OK CUDA` 行（或首个报错）补进本文件。
