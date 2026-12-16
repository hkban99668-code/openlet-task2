# 任务说明：在这台 Windows（RTX 4060 Ti 8GB）上搭 OpenLET 仿真评测环境，并给两个模型打分

> 给这台电脑上的 Claude Code 看。写于 2026-12-11。
> 请先读完整份，再按「第 0 步」开始。每完成一步，在本文件末尾的「进度记录」里追加一行。
> 涉及安装系统组件、改 Windows 设置、重启 WSL 的步骤，先告诉用户要做什么再做。

---

## 1. 背景

- 比赛：OpenLET 具身智能挑战赛 2026 冬季赛（**只有仿真赛**），赛事页 https://openlet.openatom.tech/events/openlet （页面是前端渲染，正文要用浏览器打开看；「安装训练指南」「提交说明」「常见问题」三节最重要）。
- 用户负责 **5W 机型 任务二「双臂协同搬箱」**，对应脚本 `run-scene2.sh`。
- 评分（满分 100）：稳定抓箱 10×2 + 搬到目标位 20×2 + 放上传送带 15×2 + 全部完成 10；超时每秒扣 1 分，最多扣 20。
- 训练已经完成，本机负责仿真评测和打包。
- 已有两个模型（都训练了 10 万步）：
  - ACT：`act_task2_v1/checkpoints/100000/pretrained_model`（同目录下还有 020000、040000、060000、080000）
  - DP（Diffusion Policy）：`diffusion_task2_v1/checkpoints/100000/pretrained_model`
  - 离线误差对比 DP 更好（总体 0.056 vs 0.067），**但这不是比赛分**，本任务的目的就是用官方仿真打分来定用哪个。

## 2. 目标（验收标准）

1. 官方仿真器能在这台电脑上跑起来：`./run-scene2.sh task` 能看到仿真窗口，机器人执行内置示范流程。
2. LeTools-Learning 的评测入口 `kuavo_deploy/eval.py` 能连上仿真器，加载我们的模型并跑完回合。
3. ACT 10 万步、DP 10 万步各跑 **至少 20 回合**（时间够就 50），记录每回合得分、平均分、各得分项完成率，写成 `评测结果_日期.md`。
4. 把这套流程写成可重复的步骤（脚本或文档），以后换 checkpoint 只需改一个路径。

## 3. 官方对机器的要求（来自赛事页）

- Linux x86_64，Ubuntu 22.04 或 24.04；NVIDIA GPU 且驱动正常；磁盘至少 30GB；内存建议 16GB 以上（`-j2` 编译峰值约 7GB）。
- Docker Engine + NVIDIA Container Toolkit。
- 已验证组合：Ubuntu 24.04、Docker 29.8、Driver 595.91、Toolkit 1.20；容器内 Ubuntu 20.04 + ROS Noetic + MuJoCo 3.2.3。
- 模型入口需要 X11 显示（WSLg 一般可以，`echo $DISPLAY` 要有值）。

Windows 上就是 **WSL2 + Ubuntu**。队里另一台机器（Win11 + WSL2 + RTX 5070 Ti）已经按这个路线跑通了，它的经验见下面第 6 节。

---

## 4. 步骤

### 第 0 步：先摸清这台电脑（只读，不改东西）

报告给用户：Windows 版本（10/11 及版本号）、内存总量、各盘剩余空间、`nvidia-smi` 输出（驱动版本）、是否已装 WSL 及发行版（`wsl -l -v`）、是否已有 Docker Desktop。

判断：
- 内存 < 16GB：告诉用户风险，编译一律用 `-j2`。
- C 盘剩余 < 50GB：把 WSL 发行版放到 D 盘（`wsl --export` / `wsl --import`，或安装时指定位置）。
- **已装 Docker Desktop**：它和 WSL 里自装的 Docker CE 会冲突。先问用户，建议在这个 WSL 发行版里不用 Docker Desktop 集成，改装原生 Docker CE（和队友机器一致）。

### 第 1 步：WSL2 + Ubuntu

- `.wslconfig`（`C:\Users\<用户名>\.wslconfig`）：`memory` 设为总内存的一半到 3/4（16GB 机器设 10–12GB，32GB 机器设 16GB），`swap=4GB`。
- **网络保持默认 NAT，不要改成 mirrored**（队友踩过坑：mirrored 导致 ROS 随机崩溃）。
- 发行版用 Ubuntu 22.04 或 24.04。WSL 内**不要装 NVIDIA 驱动**，用 Windows 侧驱动。
- 验收：WSL 里 `nvidia-smi` 能看到 4060 Ti。

### 第 2 步：Docker CE + NVIDIA Container Toolkit（WSL 内）

按赛事页「仿真环境 Docker 使用说明」第 2、3 节装（Docker 官方 apt 源 + NVIDIA 官方源）。
- WSL 里 systemd 可能没开：`sudo systemctl enable --now docker` 失败就用 `sudo service docker start`；`wsl --shutdown` 后要重新启动 docker。
- 验收：`docker run --rm --gpus all ubuntu nvidia-smi` 能看到 4060 Ti。
- 国内拉镜像慢可配 registry-mirrors（赛事页有列表）。

### 第 3 步：下载并加载官方仿真镜像

```bash
mkdir -p ~/openlet && cd ~/openlet
# 从 OpenLET 赛事官网的仿真环境安装说明获取下载地址，粘贴后按回车。
read -r runtime_url
curl --fail --location --retry 3 --continue-at - --output kuavo-runtime-delivery-clean-20260923.zip "$runtime_url"
unset runtime_url
sha256sum kuavo-runtime-delivery-clean-20260923.zip
# 必须等于 e550d6858e26fcfbf4910fde79897a812ba5c7cce80c879a28091beda126c194
unzip kuavo-runtime-delivery-clean-20260923.zip
cd kuavo-runtime-delivery-clean-20260923 && sha256sum -c SHA256SUMS
docker load -i kuavo-runtime-clean-0.6.1-gpu.tar.gz
docker image inspect kuavo_opensource_mpc_wbc_img:0.6.1-gpu --format '{{.Id}}'
# 期望 sha256:92d33a3a9863a6bf860326a06c4d2a26486d24b04233141d4464d850464c6262
```
（阿里云 OSS 在国内，**不要走代理**；约 2.5GB。）

验收：赛事页第 4 节那条 `docker run ... rosversion / mujoco / nvidia-smi` 检查输出 noetic、MuJoCo 3.2.3、4060 Ti。

### 第 4 步：仿真器源码 + 编译 + 跑通任务二示范

```bash
mkdir -p ~/kuavo-workspace && cd ~/kuavo-workspace
git clone --branch opensource/openlet_embodied_ai_challenge_2026 --single-branch --depth=1 \
  https://github.com/LejuRobotics/kuavo-ros-opensource
cd kuavo-ros-opensource
./run-scene2.sh setup
./run-scene2.sh build -j2      # 首次约 25 分钟，长时间无日志是正常的；成功结尾 "All 62 packages succeeded!"
./run-scene2.sh task           # 应弹出仿真窗口，机器人执行任务二内置流程；task 3 可选第 3 个预置布局（1–10）
```
（GitHub 需要代理；`run-scene1/2/3` 共用同一个容器 `kuavo-mpc-wbc`，以 `run-scene2.sh` 为准。如果 setup/build 只在 scene1 文档里写了，先读脚本确认 scene2 是否支持同样子命令。）

验收：看到仿真窗口和机器人搬箱示范。**做到这一步先截图告诉用户。**

### 第 5 步：评测端（LeTools-Learning + 我们的模型）

这是最需要你判断的一步。`kuavo_deploy/eval.py` 需要：Python 3.12 + lerobot 0.5.2 + `kuavo_humanoid_sdk` + ROS Noetic 的 Python 包 + 仿真器工作区编译出的 `kuavo_msgs` 消息包，并通过 ROS（`ROS_MASTER_URI=http://127.0.0.1:11311`）和仿真器通信。

问题是 ROS Noetic 不能直接 apt 装在 Ubuntu 22.04/24.04 上。官方的做法（赛事页「Conda 与 Docker 打包核心流程」）是：**评测端也放进一个 `ros:noetic-ros-core-focal` 镜像里，用 `--network host` 和仿真器容器通信**。推荐照这个思路做，因为最后提交比赛也必须打成这种镜像，一举两得：

1. 准备评测镜像：基于 `ros:noetic-ros-core-focal`，里面放一个 Python 3.12 环境（conda/micromamba 或 uv 都行），装 `LeTools-Learning`（main 分支）的依赖、`third_party/lerobot`（子模块，commit `a07f22e22ce88cddff1f6eddced9ea008fbfc37c`，用 `pip install -e "third_party/lerobot[dataset,diffusion]"`）、`kuavo_humanoid_sdk`（从 `kuavo-ros-opensource/src/kuavo_humanoid_sdk` 安装），以及从仿真器工作区 `devel/lib/python3/dist-packages/` 复制出来的 `kuavo_msgs`、`ocs2_msgs`（赛事页 FAQ 有说明）。
2. 赛事页 FAQ 里的已知坑都要处理：
   - Python 3.12 下 ROS 日志 `findCaller()` 死循环（LeTools 已在共享日志模块里打了补丁，确认用的是最新 main）。
   - `No module named 'kuavo_deploy.utils'`：`export PYTHONPATH=<LeTools根目录>:$PYTHONPATH`。
   - ACT 首次加载会下载 ResNet18 权重（约 45MB），容器首次运行要能联网，或预先放进 `~/.cache/torch/hub/checkpoints/resnet18-f37072fd.pth`。
3. 模型输出是 **39 维**（左臂 7 + 左手 11 + 右臂 7 + 右手 11 + 底盘 vx/vy/vyaw 3），所以 `deploy.yaml` 里必须 `env.5w_base_move: true`，否则会报 `action shape must be 18` 之类的错（FAQ 原话）。
4. `configs/deploy/deploy.yaml` 关键项（具体键名以仓库当前版本为准，先读文件和 `configs/platform/` 再改）：
   - `env.inference_env: sim`，`env.platform_type: "5w"`，`env.which_arm: both`，`env.ros_rate: 10`（数据是 10Hz）
   - `env.eef_type`：5W 用 SG100 灵巧手，去 `configs/platform/` 和 `kuavo_deploy` 里确认对应的取值
   - `inference.policy_type: act` 或 `diffusion`；`inference.pretrained_path` 指向对应的 `pretrained_model` 目录
   - **`max_episode_steps: 650`（5W 任务二上限）**；本地对比时 `eval_episodes` 先设 20
5. 先手动验证：终端 1 `./run-scene2.sh model "team-model"`，等到日志出现仿真 ready；终端 2 在评测容器里 `python kuavo_deploy/eval.py`，选自动评测（赛事页说选配置 3），看到 `Model loaded ... Model device: cuda` 后开始跑回合。
   - 出现 `service [/simulator/reset] unavailable` 说明仿真器没起来或 ROS 网络不通，不是打包问题。
   - 成功判定只看仿真端 `/simulator/success=True`。

如果你判断评测镜像这条路太绕，也可以先试更快的验证方式（例如在仿真器容器里另装一个 Python 3.12 环境跑 eval），但**不要改官方仿真器镜像本身**，也不要改评分逻辑。

### 第 6 步：打分对比

- ACT 10 万步、DP 10 万步各跑至少 20 回合，同一批布局（能固定 seed 就固定）。
- 记录：每回合总分、是否超时、四个得分项各自是否完成（抓起 / 搬到 / 放上传送带 / 全部完成）。
- 时间够的话再测 ACT 6 万步、DP 6 万步，看训练后期有没有变差。
- 8GB 显存足够推理（ACT 约 5200 万参数，DP 约 2.7 亿参数），评测时一次只跑一个模型。
- 结果写成 `评测结果_YYYYMMDD.md`，给出推荐用哪个模型和理由。

---

## 5. 模型文件怎么拿过来

从训练输出目录选择 ACT 或 DP 的 060000、100000 检查点，复制对应的 `pretrained_model` 目录。
然后用 U 盘 / 网盘 / 局域网共享拷到这台电脑，放进 WSL 里（例如 `~/openlet/models/`）。每个 `pretrained_model` 目录里有 `config.json`、`model.safetensors`、`policy_preprocessor*.json/.safetensors`、`policy_postprocessor*`、`train_config.json`，**整个目录一起拷，不要只拷 safetensors**。

评测端使用与训练时一致的 LeRobot 版本，避免模型加载失败。

## 6. 队友机器的已知经验（Win11 + WSL2 + 5070 Ti）

| 问题 | 处理 |
|---|---|
| `wsl --shutdown` 后 docker 没了 | `sudo service docker start` |
| dpkg 锁被 unattended-upgr 占用 | 等它结束或加 `-o DPkg::Lock::Timeout=600`，不要删锁文件 |
| GitHub 克隆断流 | `--depth=1 --single-branch` + 代理；代理软件开「局域网连接」，WSL 里 `export https_proxy=http://$(ip route show default \| awk '{print $3}'):<端口>` |
| AtomGit / 阿里云 OSS | 国内源，不走代理 |
| localhost 转发警告（NAT 模式） | 可忽略；**不要改成 mirrored** |
| 从聊天里粘贴的命令带反引号 | 粘贴前确认 URL 没被 markdown 包裹 |

## 7. 不要做的事

- 不要在 WSL 里装 NVIDIA 驱动。
- 不要修改官方仿真镜像、评分逻辑或 `max_episode_steps` 上限（650）。
- 不要往比赛官网提交（每任务每天只有 3 次），提交前先问用户。
- 不要删除用户已有的 WSL 发行版或 Docker 数据，需要清理时先问。

---

## 进度记录

（每完成一步追加一行：日期 时间 — 第 N 步 — 结果 / 遇到的问题）
