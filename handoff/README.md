# OpenLET 任务二服务器交接

最新接手入口为 [SG100 单位修复与 ACT / DP 仿真交接](sg100/README.md)。

## 文件位置

- clean_ab 保存清洗规则、450 条审计记录、剔除清单、A/B/C 配置和迁移脚本。
- results 和 ../docs/openlet 保存前四轮分项评分、报告及复算脚本。
- eval 保存部署模板、第四轮评测代码补丁和相机、底盘、箱体监控脚本。
- runtime 保存大文件清单和原环境说明。完整示范、模型权重和仿真镜像需另行传输。

## 训练

准备 LeTools-Learning 版本 8647bc58770ef8e79ba9526334d25a2259d505f9，按上游说明安装依赖并核对 LeRobot 0.5.2、PyAV、CUDA 可用性。原训练环境使用 Python 3.12、PyTorch 2.9.1+cu128，需提供 torchvision 的 ResNet18 初始化权重。保持已获得的数据目录结构，meta/info.json、data、videos 都在 lerobot 根目录。

设 HANDOFF、LETOOLS、DATASET、CONFIGS 为服务器上的绝对路径。CONFIGS 应为新的目录。生成三组配置后，用一次短跑验证数据解码、显存和训练速率。正式组使用 60k 步、相同初始化种子及超参数。

```bash
python "$HANDOFF/clean_ab/relocate-configs.py" "$DATASET" "$CONFIGS"
cd "$LETOOLS"
python kuavo_model/train.py --policy act --mode total --config-root "$CONFIGS/B_clean" --dry-run
python kuavo_model/train.py --policy act --mode total --config-root "$CONFIGS/B_clean" --steps=20 --save_freq=20 --output_dir="$CONFIGS/smoke"
for group in A_original B_clean C_random; do
  python kuavo_model/train.py --policy act --mode total --config-root "$CONFIGS/$group" || break
done
```

A 用原 450 条。B 从同一列表去掉 108、197。C 保留相同数量，随机去掉 120、419。450–499 留作验证。组间配置除列表和输出名称外相同，两条异常均有超过 43 秒的起步等待。第一轮清洗幅度小，评价以配对仿真为准。

## 仿真

使用官方 Task 2 MuJoCo 工作区版本 911ceb7cbd25e820a14e8ad72f2ecb0bf8ec3e23 和 0.6.1-gpu 运行时。可用上游 OpenLET 的 gitcode.com/OpenLET/kuavo-ros-opensource 仓库获取源码。按运行时交付说明准备 ROS Noetic、SDK、编译产物和 NVIDIA 渲染。旧机的 D3D12 启动参数是 WSL 专用配置。Linux 服务器需验证本机的 NVIDIA/OpenGL 渲染路径，并确认三路相机话题和帧率。

在固定版本的 LeTools-Learning 中先运行 git apply --check 再应用 eval/letools-round4.patch。补丁包含逐步耗时、控制预热和同步存图/录像相关优化。评测端 ROS Python 消息必须来自与仿真端匹配的 kuavo_msgs。ROS1 主节点和两个进程需要在同一私有网络可达。

在仿真运行时中 source ROS 与工作区 setup.bash 后启动单 seed 的模型入口。

```bash
export ROBOT_VERSION=400062
rosrun data_challenge_simulator model_entry.py --task-id 2 --model-name act60k-B-seed28 --seed 28
```

看到 initialization complete 后，复制 eval/act-template.yaml，填入该评测进程可见的 pretrained_model 绝对路径，seed 和 start_seed 都改为本次种子。评测端在已安装 LeTools 与 ROS 依赖的环境运行。

```bash
python -u kuavo_deploy/src/scripts/script_auto_test.py --task auto_test --config /absolute/path/to/deploy.yaml
```

每个回合保存官方 average.json 和评测日志，避免新的会话覆盖汇总文件。三组分别跑 seed 28–32、每回合 650 步，比较官方分项、双手接触与离桌是否重叠。eval/monitor.py 接收输出 CSV 路径与监控秒数，应在仿真 ROS 环境下运行。新服务器端到端环境尚待复测。

## 大文件

约 5.73 GB 的完整示范、本地预训练对照权重和 2.4 GB 仿真运行时单独传输。可从旧数据服务器、已获授权的文件库或 Windows 本地副本用 SSH/SCP 同步。具体路径见 runtime/ASSETS.md。新训练产出的模型目录应保存到服务器持久存储。
