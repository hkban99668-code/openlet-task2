# OpenLET 任务二「双臂协同搬箱」—— Mac 本机环境配置教程

> 更新：2026-12-09 ｜ 适用：MacBook Air（Apple M5，16GB，macOS 27.2.1）
> 依据：队内《环境与数据配置 SOP》+ 赛事页 openlet.openatom.tech/events/openlet + LeTools-Learning main 分支 README

---

## 0. 先说结论：你现在的第一步

**冬季赛只有仿真赛**（2026-09-29 至 2027-03-01），真机赛要到春季赛、且需先过仿真解锁线。所以眼下的目标就是：在仿真里把任务二分数做上去。

官方仿真器和提交流程**硬性要求 Linux x86_64 + NVIDIA GPU**（Docker + NVIDIA Container Toolkit），你的 Mac 是 Apple Silicon、没有 CUDA，因此：

| 事情 | Mac 能做吗 | 说明 |
|---|---|---|
| 搭 LeTools 训练环境（Python/LeRobot） | ✅ 能 | 去掉 ROS 依赖，用 MPS 加速 |
| 下载、查看、校验任务二数据集 | ✅ 能 | 磁盘剩余 139GB，够用 |
| ACT / DP 小规模冒烟训练、调通配置 | ✅ 能 | 只用来跑通流程和粗比较，不适合正式训练 |
| 正式训练（10 万步级别） | ⚠️ 不推荐 | 太慢，且 16GB 统一内存吃紧 |
| 运行官方仿真器 / 本地评测 | ❌ 不能 | 镜像是 amd64 + GPU 版，需要 `--gpus all` |
| 打包提交镜像 | ❌ 不能 | conda-pack 需要 Linux 环境 + 在 GPU 机上自检 |

**所以第一步分两条线同时走（今天就做）：**

1. **在 Mac 上把训练环境 + 任务二数据配好**（本教程第 1–6 节，约 1–2 小时，大头是下载数据）。
2. **立刻落实一台 NVIDIA GPU 机器**用于仿真评测和正式训练（第 7 节）：首选队长那台已装好仿真镜像的 WSL 机器（RTX 5070 Ti，SOP 第 1–5 步已完成），或者租云 GPU。没有它，12-10 的 ACT vs DP 对比和 12-12 的保底提交都做不了。

另外请确认：队伍已报名并审核通过（否则提交的成绩会作废）、你已有 AtomGit 账号和访问令牌（下载数据要用）。

---

## 1. 本机检查结果（2026-12-09 实测）

| 项目 | 结果 | 是否需要处理 |
|---|---|---|
| 机型 / 芯片 | MacBook Air (Mac17,3) / Apple M5，10 核 | — |
| 内存 | 16 GB | 训练时 batch 要小 |
| 磁盘 | 460GB，剩余 139GB | 够用 |
| conda | 26.7.2（Homebrew 装的 Miniforge，`/opt/homebrew/Caskroom/miniforge/base`） | 已有，不用再装 |
| 已有环境 | base、d2l、exp4 等，**没有 letools** | 需要新建 |
| 系统 python3 | 3.9.6 | 不用它，用 conda 的 3.12 |
| git / brew / uv / docker | 都有（Docker 29.6.2，分配约 8GB 内存） | — |
| git-lfs | **未安装** | 需要装 |
| ffmpeg | **未安装** | 建议装（数据视频是 AV1 编码） |

---

## 2. 安装基础工具

```bash
brew install git-lfs ffmpeg
git lfs install
```

**通过标准**：`git lfs version` 和 `ffmpeg -version` 都有输出。

---

## 3. 克隆代码

建议工作区放在不含中文的路径（有些工具对中文路径不友好），本文统一用 `~/openlet_ws`：

```bash
mkdir -p ~/openlet_ws && cd ~/openlet_ws
git clone -b main --depth=1 https://github.com/LejuRobotics/LeTools-Learning
cd LeTools-Learning
# 拉 LeRobot 子模块，并切到官方脚本指定的 commit
git submodule update --init --recursive --jobs 8
git -C third_party/lerobot checkout a07f22e22ce88cddff1f6eddced9ea008fbfc37c
```

> GitHub 拉不动时：开代理，或者把 submodule 那行换成
> `git -c url."https://gh-proxy.com/https://github.com/".insteadOf="https://github.com/" submodule update --init --recursive --jobs 8`
> （这是官方 setup_env.sh 里用的镜像写法）。

**通过标准**：`ls third_party/lerobot/pyproject.toml` 存在。

仿真器仓库 kuavo-ros-opensource 在 Mac 上跑不起来，**只想看源码/评分逻辑时**再克隆：

```bash
cd ~/openlet_ws
git clone -b opensource/openlet_embodied_ai_challenge_2026 --single-branch --depth=1 \
  https://github.com/LejuRobotics/kuavo-ros-opensource
```

---

## 4. 创建 letools 训练环境（Mac 版）

官方 `setup_env.sh` 第 1 步会装一整套 ROS Python 包（rosbag、gazebo_ros…），这些在 Mac 上没有也用不到；第 2 步的 `requirements.txt` 里还有 `kuavo_humanoid_sdk`（部署/真机用）。Mac 上**只装训练需要的部分**：

```bash
conda create -n letools python=3.12 -y
conda activate letools
cd ~/openlet_ws/LeTools-Learning

# 只对当前环境换 pip 源（不改全局配置）
export PIP_INDEX_URL=https://pypi.tuna.tsinghua.edu.cn/simple

# 去掉 Mac 上用不到的部署依赖后安装主依赖
grep -v -E "^kuavo_humanoid_sdk" requirements.txt > /tmp/req_mac.txt
pip install -r /tmp/req_mac.txt

# LeRobot 本体 + 训练/数据集 + Diffusion Policy 依赖（ACT 无额外依赖）
pip install -e "third_party/lerobot[training,dataset,diffusion]"
```

**通过标准**：

```bash
python - <<'EOF'
import torch, lerobot
print("torch", torch.__version__)
print("MPS 可用:", torch.backends.mps.is_available())
print("lerobot", getattr(lerobot, "__version__", "?"))
EOF
```

期望：`MPS 可用: True`，lerobot 为 0.5.x（SOP 里写的是 0.5.2）。

> 常见坑
> - `pip install -r` 中 `-e .` 一行要求你**在 LeTools-Learning 根目录**执行。
> - 某个包没有 macOS arm64 轮子导致失败时，先把它从 `/tmp/req_mac.txt` 删掉再装，并记下来；训练只依赖 torch / lerobot / hydra 这几样。
> - 不要装 flash-attn（只有 gr00t 用，且需要 CUDA）。

---

## 5. 下载任务二数据集

数据在 AtomGit：`OpenLET/Embodied-Data-Manipulation-Challenge`。**整仓 366GB，千万别整仓拉**，赛事子集约 17.7GB（3 个任务合计 600 episodes），你只需要任务二那部分。

### 5.1 网页操作（一次性）

1. 登录 ai.atomgit.com
2. 打开数据集页 ai.atomgit.com/OpenLET/Embodied-Data-Manipulation-Challenge
3. 头像 → 设置 → 个人访问令牌 → 生成（勾选仓库读取），复制保存

### 5.2 只克隆目录结构（不下载大文件）

```bash
mkdir -p ~/openlet_ws/data && cd ~/openlet_ws/data
GIT_LFS_SKIP_SMUDGE=1 git clone https://ai.atomgit.com/OpenLET/Embodied-Data-Manipulation-Challenge.git
```

用户名填 AtomGit 用户名，**密码填令牌**。AtomGit 是国内源，**关掉代理**会更快。

**通过标准**：`du -sh Embodied-Data-Manipulation-Challenge` 只有几十 MB。

### 5.3 找到任务二目录，只拉它

```bash
cd Embodied-Data-Manipulation-Challenge
git lfs ls-files | awk '{print $3}' | cut -d/ -f1-3 | sort -u | head -50
# 找名字里带 5w / task2 / scene2 / box / 搬箱 之类的目录
git lfs pull --include="<任务二子目录>/**"
```

**通过标准**：该目录下有 `meta/info.json`、`meta/stats.json`、`data/chunk-000/*.parquet`、`videos/...`（LeRobot v3 结构）。

> 如果分不清哪个是任务二，打开各目录的 `meta/tasks.parquet` 或 `meta/info.json` 看任务描述，或在 QQ 群 1003220737 问。

---

## 6. 校验数据 + MPS 冒烟训练

### 6.1 看数据长什么样（很重要）

```bash
cat <任务二目录>/meta/info.json | python -m json.tool | head -80
```

重点看：

- `total_episodes`、`fps`（官方示例是 10Hz）
- `observation.state` 和 `action` 的维度与名字。**任务二是双臂任务**，应当同时包含左右臂；官网示例 info.json 是单右臂（18 维状态 / 21 维动作 = 7 臂 + 11 手 + 3 底盘），那是别的任务的，别照抄。
- `action` 末尾若有 `vx, vy, vyaw`（底盘速度），部署时 `deploy.yaml` 要设 `env.5w_base_move: true`，否则会报 `action shape must be 18` 一类的错（官网 FAQ 原话）。
- 相机键名（如 `observation.images.head_cam_h`、腕部相机），视频编码是 AV1。

### 6.2 用 Python 读一下

```bash
conda activate letools
python - <<'EOF'
ROOT = "/Users/<用户名>/openlet_ws/data/Embodied-Data-Manipulation-Challenge/<任务二子目录>"
try:
    from lerobot.datasets.lerobot_dataset import LeRobotDataset      # lerobot 0.5.x
except ImportError:
    from lerobot.common.datasets.lerobot_dataset import LeRobotDataset  # 旧版路径
ds = LeRobotDataset(repo_id="local/task2", root=ROOT)
print("episodes:", ds.num_episodes, "frames:", len(ds))
s = ds[0]
for k, v in s.items():
    print(k, getattr(v, "shape", v))
EOF
```

**通过标准**：能打印出 episode 数和第一帧各字段的形状。若视频解码报错，先确认装了 ffmpeg；仍不行就在训练配置里把视频后端改成 `pyav`。

### 6.3 ACT / DP 冒烟训练（只为跑通流程）

编辑 `configs/train/lerobot/act.yaml`：

```yaml
dataset:
  repo_id: "local/task2"
  root: /Users/<用户名>/openlet_ws/data/Embodied-Data-Manipulation-Challenge/<任务二子目录>
training:
  output_dir: "outputs/train/act_mac_smoke"
  batch_size: 8        # 16GB 内存，先从 8 起
  steps: 2000          # 冒烟用，正式训练再拉到 10 万步
  save_freq: 1000
  num_workers: 4
wandb:
  enable: false
```

设备：`configs/train/lerobot/total/act_total.yaml` 里 `policy.device` 默认是 `"cuda"`，Mac 上改成 `"mps"`（只在 Mac 本地改，别提交到 GPU 机）。

```bash
cd ~/openlet_ws/LeTools-Learning
export PYTORCH_ENABLE_MPS_FALLBACK=1     # MPS 不支持的算子自动回落到 CPU
python kuavo_model/train.py --policy act --dry-run   # 先看解析后的配置，确认 device=mps、root 正确
python kuavo_model/train.py --policy act
```

DP 同理：改 `configs/train/lerobot/diffusion.yaml`（官方默认 batch 16、`n_obs_steps: 2`、`horizon: 16`、`n_action_steps: 8`），把 `total/diffusion_total.yaml` 的 device 改成 mps，然后 `--policy diffusion`。

**通过标准**：两种策略都能开始训练、loss 下降、能存出 checkpoint。记下每秒步数，用来估算正式训练该放到哪台机器。

> Mac 冒烟训练**不能**用来判断 ACT 和 DP 谁更好，分数只能在仿真里测出来。

---

## 7. GPU 机器：仿真评测、正式训练和提交都在这里

两种方案，按优先级：

**方案 A：队长的 WSL 机器（推荐）**
SOP 显示那台机器（RTX 5070 Ti，Ubuntu-24.04 on WSL2）已完成 Docker、NVIDIA Toolkit、仿真镜像加载和仓库克隆，还差 SOP 第 6–9 步（conda、git-lfs、数据、自检）。和队长约好机时，把 SOP 第 6–9 步跑完，就能：

```bash
cd ~/kuavo-workspace/kuavo-ros-opensource
./run-scene2.sh setup        # 首次建容器（任务二用 scene2）
./run-scene2.sh build -j2    # 首次编译约 25 分钟；内存够可去掉 -j2（默认 -j8 约 10 分钟）
./run-scene2.sh task         # 看内置示范流程
./run-scene2.sh model "team-model"   # 启动模型评测入口，ready 后另开终端跑 python kuavo_deploy/eval.py
```

（命令来自赛事页「安装训练指南」，入口需要 X11 桌面：WSLg 一般自带，`echo $DISPLAY` 有值即可。）

**方案 B：云 GPU**

- **只训练**：AutoDL 等按小时租的 4090/5090 容器实例即可，把数据上传或在云上从 AtomGit 直接拉。
- **训练 + 仿真评测**：需要能跑 Docker 且带 GPU 的**完整云服务器（ECS/VM）**，Ubuntu 22.04/24.04 amd64。注意 AutoDL 这类容器实例**里面不能再跑 Docker**，跑不了官方仿真器。无显示器的服务器还要配 Xvfb 或 VNC 提供 X11。

Mac 和 GPU 机之间的分工建议：Mac 上改配置、看数据、写代码，用 git 同步；GPU 机上训练、评测、打包。

---

## 8. 和你的时间线对上

| 日期 | 目标 | 在哪做 | 本教程对应 |
|---|---|---|---|
| 12-08（已过期） | 训练环境 | Mac + GPU 机 | 第 2–6 节 + 第 7 节 |
| 12-10 | ACT vs DP 定方法 | GPU 机：两者各训一个短程版本，在 `run-scene2.sh` 里各评若干回合比分数 | 第 6.3 节配置直接复用，device 改回 cuda |
| 12-12 | 官方预训练模型拿保底分 | GPU 机 | 赛事页没找到任务二的官方 ACT/DP 预训练权重，只提到 Lingbot-VLA、KUAVO-VLA 模型支持，**需在 QQ 群或 letools.lejurobot.com 确认权重下载位置** |
| 12-14 | 基线出分 | GPU 机打包提交 | 赛事页「提交说明」：zip 内只放镜像 tar + `run_with_gpu.sh`，命名 `队伍名_task2`；`deploy.yaml` 里 `eval_episodes: 100`，**5W 任务二 `max_episode_steps` 不超过 650**；每任务每天 3 次有效提交 |
| 之后 | 调参到 60+ | GPU 机 | — |

任务二评分（满分 100）：稳定抓箱 10×2 + 搬到目标位置 20×2 + 放上传送带 15×2 + 全部完成 10；超时每秒扣 1 分，最多扣 20。随机项：光照、箱子位置 ±10cm、箱子颜色、目标位置 ±10cm。所以 60 分大致等于「两个箱子都抓起并搬到位」，放上传送带是加分项。

---

## 9. 自检清单

- [ ] `brew` 装好 git-lfs、ffmpeg
- [ ] `~/openlet_ws/LeTools-Learning` 克隆完成，lerobot 子模块在指定 commit
- [ ] `conda activate letools` 后 `import torch, lerobot` 正常，MPS 可用
- [ ] 任务二数据只拉了对应子目录，`meta/info.json` 看过，知道 state/action 维度
- [ ] Python 能读出数据集第一帧
- [ ] ACT、DP 在 Mac 上各跑通 2000 步冒烟训练
- [ ] 已和队长约好 GPU 机时，或已租好云 GPU
- [ ] 队伍报名审核通过，已进 QQ 群 1003220737
