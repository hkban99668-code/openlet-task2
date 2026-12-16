# OpenLET 具身智能挑战赛 —— 环境与数据配置 SOP

| 项目 | 内容 |
|---|---|
| 适用赛事 | OpenLET 具身智能挑战赛 2026 冬季赛（仿真赛，2026-12-31 截止） |
| 适用机器 | Windows 11 + WSL2，RTX 5070 Ti Laptop（驱动 621.47），32GB 内存 |
| 负责人 | 深智01 队长 |
| 更新日期 | 2026-12-04 |
| 官方资料 | 赛事页 openlet.openatom.tech/events/openlet ；工具链文档 www.letools.lejurobot.com |

---

## 0. 状态总览

| 步骤 | 内容 | 状态 |
|---|---|---|
| 1 | Windows 侧 .wslconfig 内存调整 | ✅ 已完成（16GB） |
| 2 | WSL Ubuntu-24.04 发行版创建 | ✅ 已完成（用户 openlet） |
| 3 | Docker CE + NVIDIA Container Toolkit | ✅ 已完成（Docker 29.10.1） |
| 4 | 仿真镜像下载、加载、校验 | ✅ 已完成（SHA256 OK） |
| 5 | 赛事仓库克隆 | ✅ 已完成（~/kuavo-workspace） |
| 6 | Conda + LeTools 训练环境 | ⬜ 待执行（conda 未安装） |
| 7 | git-lfs 安装 | ⬜ 待执行 |
| 8 | 训练数据集下载（17.7GB） | ⬜ 待执行（需 AtomGit 登录） |
| 9 | 全链路自检 | ⬜ 待执行 |
| 10 | 官网报名 + QQ 群 | ⬜ 待执行 |

---

## 1. Windows 侧：.wslconfig 内存调整【已完成】

文件位置：`C:\Users\<用户名>\.wslconfig`

```ini
[wsl2]
memory=16GB
swap=2GB
```

修改后在 PowerShell 执行并验证：

```powershell
wsl --shutdown
wsl -d Ubuntu-24.04 -- bash -lc "free -h | grep Mem"
```

**通过标准**：Mem 总量约 15Gi。

**回滚**：将 memory 改回 8GB 后再次 `wsl --shutdown`。

**注意**：`wsl --shutdown` 会关闭所有发行版；重启后 Ubuntu-24.04 内 Docker 不会自动拉起，需执行：

```bash
sudo service docker start
docker ps   # 有输出表头即正常
```

---

## 2. WSL Ubuntu-24.04 发行版【已完成，队友复刻用】

PowerShell 执行（不影响原有 Ubuntu-20.04）：

```powershell
wsl --install -d Ubuntu-24.04 --no-launch
wsl -d Ubuntu-24.04
```

首次启动按提示创建用户（本机用户名：openlet）。

**通过标准**：`wsl -l -v` 显示 Ubuntu-24.04 为 VERSION 2。

> 若商店下载超时，用离线包：浏览器打开 aka.ms/wslubuntu2404 下载 .appx，再执行
> `wsl --install --from-file <文件路径>`。

---

## 3. Docker CE + NVIDIA Container Toolkit【已完成】

### 3.1 Docker Engine（Ubuntu-24.04 内执行）

```bash
sudo apt update && sudo apt install -y ca-certificates curl
sudo install -m 0755 -d /etc/apt/keyrings
sudo curl -fsSL https://download.docker.com/linux/ubuntu/gpg -o /etc/apt/keyrings/docker.asc
sudo chmod a+r /etc/apt/keyrings/docker.asc
sudo tee /etc/apt/sources.list.d/docker.sources >/dev/null <<'EOF'
Types: deb
URIs: https://download.docker.com/linux/ubuntu
Suites: noble
Components: stable
Architectures: amd64
Signed-By: /etc/apt/keyrings/docker.asc
EOF
sudo apt update
sudo apt install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
sudo systemctl enable --now docker || sudo service docker start
sudo usermod -aG docker $USER && newgrp docker
```

**通过标准**：`docker version` 与 `docker info` 无报错。

### 3.2 NVIDIA Container Toolkit（WSL 内严禁安装 NVIDIA 驱动）

```bash
sudo apt-get install -y --no-install-recommends ca-certificates curl gnupg2
curl -fsSL https://nvidia.github.io/libnvidia-container/gpgkey | \
  sudo gpg --dearmor -o /usr/share/keyrings/nvidia-container-toolkit-keyring.gpg
curl -s -L https://nvidia.github.io/libnvidia-container/stable/deb/nvidia-container-toolkit.list | \
  sed 's#deb https://#deb [signed-by=/usr/share/keyrings/nvidia-container-toolkit-keyring.gpg] https://#g' | \
  sudo tee /etc/apt/sources.list.d/nvidia-container-toolkit.list >/dev/null
sudo apt-get update && sudo apt-get install -y nvidia-container-toolkit
sudo nvidia-ctk runtime configure --runtime=docker
sudo systemctl restart docker
```

**通过标准**：`docker run --rm --gpus all ubuntu nvidia-smi` 能看到 RTX 5070 Ti。

---

## 4. 仿真镜像下载与加载【已完成】

```bash
mkdir -p ~/openlet && cd ~/openlet
# 从 OpenLET 赛事官网的仿真环境安装说明获取下载地址，粘贴后按回车。
read -r runtime_url
curl --fail --location --retry 3 --continue-at - --output kuavo-runtime-delivery-clean-20260923.zip "$runtime_url"
unset runtime_url
```

校验与加载（约 2.51GB）：

```bash
cd ~/openlet
sha256sum kuavo-runtime-delivery-clean-20260923.zip
# 期望值：e550d6858e26fcfbf4910fde79897a812ba5c7cce80c879a28091beda126c194
unzip kuavo-runtime-delivery-clean-20260923.zip
cd kuavo-runtime-delivery-clean-20260923
sha256sum -c SHA256SUMS
docker load -i kuavo-runtime-clean-0.6.1-gpu.tar.gz
```

**通过标准**：

```bash
docker image inspect kuavo_opensource_mpc_wbc_img:0.6.1-gpu --format '{{.Id}}'
# 期望：sha256:92d33a3a9863a6bf860326a06c4d2a26486d24b04233141d4464d850464c6262
```

---

## 5. 赛事仓库克隆【已完成】

```bash
mkdir -p ~/kuavo-workspace && cd ~/kuavo-workspace
git clone --branch opensource/openlet_embodied_ai_challenge_2026 --single-branch --depth=1 \
  https://github.com/LejuRobotics/kuavo-ros-opensource
git clone -b main --depth=1 https://github.com/LejuRobotics/LeTools-Learning
```

**通过标准**：两个目录均存在；`git branch --show-current` 分别输出赛事分支与 main。

> GitHub 直连易断流：挂代理（见 8.1）或保持 --depth=1 --single-branch。

---

## 6. Conda + LeTools 训练环境【待执行，必须进 WSL】

Ubuntu-24.04 内当前无 conda，先装 Miniforge（推荐清华镜像）：

```bash
wget https://mirrors.tuna.tsinghua.edu.cn/github-release/conda-forge/miniforge/LatestRelease/Miniforge3-Linux-x86_64.sh -O ~/miniforge.sh
bash ~/miniforge.sh -b -p $HOME/miniforge3
~/miniforge3/bin/conda init bash
exec bash   # 重新加载 shell，出现 (base) 前缀
```

**通过标准**：`which conda` 有输出。

创建赛事环境并安装依赖：

```bash
conda config --set channel_priority flexible
conda create -n letools python=3.12 -y
conda activate letools
cd ~/kuavo-workspace/LeTools-Learning
chmod +x setup_env.sh
bash setup_env.sh
```

**通过标准**：

```bash
python -c "import lerobot; print(lerobot.__version__)"
# 期望：0.5.2（若导入方式不同，改用 from lerobot import ... 再试）
```

> setup_env.sh 安装慢时，可先设置 pip 镜像：
> `pip config set global.index-url https://pypi.tuna.tsinghua.edu.cn/simple`

---

## 7. 训练数据集下载【待执行，必须进 WSL】

数据集：AtomGit 平台 OpenLET/Embodied-Data-Manipulation-Challenge
- 整仓 366GB，**赛事子集仅 17.7GB（600 episodes / Kuavo 5W / LeRobot v3）**，严禁整仓拉取
- 游客访问受限，需先登录

### 7.1 网页操作（一次性，需本人）

1. 打开 ai.atomgit.com 注册/登录
2. 进入数据集页 ai.atomgit.com/OpenLET/Embodied-Data-Manipulation-Challenge
3. 头像 → 设置 → 个人访问令牌 → 生成 token（勾选仓库读取权限），复制保存

### 7.2 安装 git-lfs 并克隆结构（不拉大文件）

```bash
sudo apt-get install -y git-lfs
git lfs install
mkdir -p ~/openlet/data && cd ~/openlet/data
GIT_LFS_SKIP_SMUDGE=1 git clone https://ai.atomgit.com/OpenLET/Embodied-Data-Manipulation-Challenge.git
```

克隆时：用户名填 AtomGit 用户名，**密码填 7.1 生成的 token**。

**通过标准**：`du -sh Embodied-Data-Manipulation-Challenge` 仅几十 MB（大文件为指针）。

### 7.3 确认子集目录后按需拉取

```bash
cd Embodied-Data-Manipulation-Challenge
git lfs ls-files | head -20
# 找到赛事数据所在目录（17.7GB / 600 episodes），只拉该目录：
git lfs pull --include="<子目录>/*"
```

**通过标准**：`du -sh` 约 17.7GB；目录内含 LeRobot v3 结构（meta/stats.json、data/chunk-*/episode_*.parquet）。

### 7.4 验证可读

```bash
conda activate letools
python - <<'EOF'
from lerobot.common.datasets.lerobot_dataset import LeRobotDataset
ds = LeRobotDataset(repo_id="local/challenge",
                    root="/home/<用户名>/openlet/data/Embodied-Data-Manipulation-Challenge/<子目录>")
print(len(ds))
EOF
```

**通过标准**：打印 episodes 总数（600 或子集数），无报错。若导入路径报错，改用 `from lerobot import LeRobotDataset`。

> AtomGit 为国内源，下载时**不要挂代理**，直连速度更快。

---

## 8. 全链路自检【待执行】

```bash
# 8.1 容器内 ROS / MuJoCo / GPU
docker run --rm --gpus all --entrypoint bash kuavo_opensource_mpc_wbc_img:0.6.1-gpu -lc \
 'source /opt/ros/noetic/setup.bash && echo "ROS: $(rosversion -d)" && \
  python3 -c "import mujoco; print(\"MuJoCo:\", mujoco.__version__)" && \
  nvidia-smi --query-gpu=name,driver_version --format=csv,noheader'
# 期望：ROS: noetic / MuJoCo: 3.2.3 / RTX 5070 Ti

# 8.2 训练环境
conda activate letools && python -c "import lerobot" && echo TRAIN-OK

# 8.3 数据集
ls ~/openlet/data/Embodied-Data-Manipulation-Challenge/<子目录>/data | head
```

三项全过即可开始：rosbag→LeRobot 数据转换（configs/data/KuavoRosbag2Lerobot.yaml）→ ACT/DP 训练（configs/train/lerobot/act.yaml）→ 仿真评测提交（每任务每天 3 次）。

---

## 9. 常见问题与既知教训

| 问题 | 处理 |
|---|---|
| WSL 内代理 | 宿主机 Clash Verge 混合端口 **7897**；需在 Verge 开「局域网连接」；WSL 内 `export https_proxy=http://$(ip route show default | awk '{print $3}'):7897`。GitHub 用，AtomGit/阿里云 OSS 不用 |
| wsl --shutdown 后 docker 没了 | `sudo service docker start` |
| dpkg 锁被 unattended-upgr 占用 | 等待释放或加 `-o DPkg::Lock::Timeout=600`，不要删锁文件 |
| 从聊天窗口粘贴命令带进反引号 | 粘贴前确认命令纯净，URL 不要被 markdown 反引号包裹 |
| GitHub 大仓克隆断流 | --depth=1 --single-branch + 代理 |
| localhost 转发警告（NAT 模式） | 可忽略；.wslconfig 已固定 NAT，勿改回 mirrored（曾导致 ROS 全家随机崩溃） |

---

## 10. 报名事项【待执行】

1. 队长在 openlet.openatom.tech/events/openlet/register 创建队伍「深智01」（1–5 人）
2. 生成邀请链接发给四名队员，队员登录确认；全员确认后提交报名
3. 加入 QQ 群 **1003220737**，备注格式：深智01-姓名
4. **通过标准**：队伍状态显示「报名审核通过」

---

## 附：角色分工速查

| 成员 | 职责 | 本周目标 |
|---|---|---|
| 队长 | 环境基建、评测流水线、Git 规范、合并权限 | 本 SOP 全部完成 |
| 队员 B（数据） | 数据集下载、rosbag→LeRobot 转换与增广 | 完成 6/7/8 步，产出可训练数据集 |
| 队员 C（训练） | 任务二：双臂协同搬箱（ACT/DP 基线） | 首个 checkpoint，仿真非零分 |
| 队员 D（训练） | 任务一零件取放拨杆 + 任务三小件循环上料 | 两任务各一个 baseline 提交 |
| 队员 E（评测） | 每日 3 次提交额度管理、分数台账、榜单跟踪 | 台账建立，≥1 次有效提交 |
