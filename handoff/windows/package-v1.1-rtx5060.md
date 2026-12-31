# OpenLET 5W 任务二 v1.1 GPU 终验（Windows RTX 5060）

把这份文件交给 Windows Agent 执行。目标是验证最终交付包在 NVIDIA GPU 上能启动、找到评测入口并用原权重完成一次 CUDA 推理。无需训练或跑仿真回合。用户自行提交 OpenLET。

1. 使用 Windows 的 WSL2 Linux 终端，确认 Docker Desktop 处于 Linux 容器模式，WSL 发行版可以运行 `docker version`。如果 Docker 后端不可用、GPU 检查失败或磁盘空间不足，停在该步骤并记录报错。
2. 找到从 Mac 传来的 `ACT-5W-task2-v1.1.zip`。将 ZIP 放进新的验收目录，把本仓库的 `handoff/windows/audit-v1.1-gpu.sh` 放到同一目录。ZIP 一般在 Windows 磁盘对应的 `/mnt/c` 或 `/mnt/d` 下。文件缺失时记录实际查找位置，并等待传包。检查解压目录与 Docker 虚拟磁盘都有足够空间。
3. 在验收目录保存下面脚本为 `run-audit.sh`，用 `bash run-audit.sh` 执行。它会检查现有同名容器、校验 ZIP、校验两个成员，从交付包加载镜像，测试实际启动器，再跑 CUDA 推理。遇到同名容器或 v1.1 镜像仍在使用时，先确认现有任务的归属。

```bash
#!/usr/bin/env bash
set -euo pipefail
exec > >(tee gpu-v1.1-windows.log) 2>&1

archive=ACT-5W-task2-v1.1.zip
tag=shenzhi01_task2:latest
container=shenzhi01_task2_5w
expected_image=sha256:90817bb55b279e31d6f1283e369f8133d52917d05097c7ec5c82bc08a95e6873

docker version
if command -v nvidia-smi >/dev/null 2>&1; then
    nvidia-smi --query-gpu=name,driver_version --format=csv,noheader
else
    /usr/lib/wsl/lib/nvidia-smi --query-gpu=name,driver_version --format=csv,noheader
fi

if docker container inspect "$container" >/dev/null 2>&1; then
    echo "已有同名容器，请先核实归属和状态。"
    exit 1
fi

printf '%s  %s\n' 1d56d206ba0a3751aceeabf58020163fd97e31b9d8832bf2e6ec1d66feffd5b9 "$archive" | sha256sum -c -
unzip -t "$archive"
test "$(unzip -Z -1 "$archive" | LC_ALL=C sort)" = "$(printf '%s\n' image.tar run_with_gpu.sh)"
unzip -o "$archive" image.tar run_with_gpu.sh
bash -n run_with_gpu.sh

docker load -i image.tar
test "$(docker image inspect "$tag" --format '{{.Id}}')" = "$expected_image"
test "$(docker image inspect "$tag" --format '{{.Os}}/{{.Architecture}} {{json .Config.Entrypoint}} {{json .Config.Cmd}}')" = 'linux/amd64 ["/ros_entrypoint.sh"] ["bash"]'
trap 'docker container rm "$container" >/dev/null 2>&1 || true' EXIT
printf '%s\n' 'set -e' 'python -V' 'python3 -V' \
    'python kuavo_deploy/src/scripts/script_auto_test.py --help' | bash run_with_gpu.sh
bash audit-v1.1-gpu.sh
```

4. 两条 Python 版本命令通过、评测入口帮助正常、CUDA 脚本退出码为 0 并输出 `BOOT_OK CUDA`，才记为 GPU 终验通过。若失败，记录首个失败步骤、原始错误与退出码。显存不足时可以关闭本次验收之外的自有 GPU 任务后重试一次，保留两次结果。
5. 将结果写到 `results/package-v1.1/windows-rtx5060.md`，同步到本仓库 `progress/windows`，保留分支上已有进度。写明 ZIP SHA-256、GPU 型号和驱动、各项通过情况，以及 `BOOT_OK CUDA` 行或首个错误。可以附脱敏日志。公开仓库只同步结果文档和脱敏日志。完成后回报结果链接和 commit。CUDA 单步结果只用于启动验收。
