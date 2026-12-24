# 大文件来源

| 文件 | 来源 |
|---|---|
| 任务二完整 LeRobot v3 示范 | Windows 的 D:/openlet_eval/results/clean_ab/local_data/lerobot。38 个文件，总计 5,734,244,180 字节，也可从原数据服务器的 /user-storage/user1107/openlet/data/task2_box_move/lerobot 读取。 |
| ACT、Diffusion Policy 各 60k 和 100k 对照权重 | Windows 的 D:/openlet_models/models。包含各 checkpoint 的 pretrained_model，历史基线可选用。 |
| 仿真镜像交付包及原说明 | 旧机 WSL 的 /root/openlet/kuavo-runtime-delivery-clean-20260923。需要 kuavo-runtime-clean-0.6.1-gpu.tar.gz、README.md 和 SHA256SUMS。 |
| ResNet18 初始化缓存 | Windows 的 D:/openlet_eval/resnet18-f37072fd.pth，放入训练用户的 Torch Hub checkpoints 缓存，或由 torchvision 下载安装。 |

原始数据副本包含验证集。训练组仅由配置中的 episode 列表选择。模型仓库中的配置文件无法替代模型权重。新服务器需要私有传输这些文件或从有访问权限的源获得。

仿真镜像已发布为 [GitHub Release](https://github.com/hkban99668-code/openlet-task2/releases/tag/kuavo-runtime-0.6.1-gpu)。下载三个分卷和校验文件后按发布页命令合并。
