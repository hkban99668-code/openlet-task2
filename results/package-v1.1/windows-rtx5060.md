# v1.1 原包 Windows 验收 · RTX 4060 Ti

2026-12-31 北京时间，issue #6。文件名沿用交接约定。此前「本机未找到 ZIP」已由本轮复验取代。环境为 Windows、WSL2 Ubuntu 24.04、Docker Engine 29.10.2、NVIDIA GeForce RTX 4060 Ti 8 GB、驱动 610.88。依据 main 248cea9 的 handoff/windows/package-v1.1-rtx5060.md。

- D:/ACT-5W-task2-v1.1.zip，5,655,034,918 字节，小于 40 GB。Windows 和 WSL SHA-256 一致，均为 `1d56d206ba0a3751aceeabf58020163fd97e31b9d8832bf2e6ec1d66feffd5b9`。unzip -t 两项 OK。根目录仅 image.tar (5,655,033,344 B) 和 run_with_gpu.sh (1,224 B)，bash -n 通过。
- 初始无同名镜像或容器。由原 ZIP 解包、docker load 得 shenzhi01_task2:latest，linux/amd64，ENTRYPOINT ["/ros_entrypoint.sh"]，CMD ["bash"]。逐项复算 OCI blob SHA-256，核对索引、manifest 和三层的大小与摘要，docker inspect 三个 RootFS diffID 均同配置。Docker ID 等于 manifest `sha256:90817bb55b279e31d6f1283e369f8133d52917d05097c7ec5c82bc08a95e6873`。config 摘要是另一个对象 `sha256:ceafcff520b00e00eee2b56497c80ab8c4a6b7adaea9dac1dbb922b8d7f3455f`。
- 缺省 Bash 启动器实测 python 与 python3 均为 3.12.16，python kuavo_deploy/src/scripts/script_auto_test.py --help 输出 auto_test 和 --config，正常退出。外部辅助脚本 audit-v1.1-gpu.sh 初次因 Windows CRLF 报第 2 行 pipefail invalid option name，仅将 WSL 中辅助脚本副本转为 LF 后重新运行，原包不变。
- GPU 验收通过，辅助脚本退出码 0。实读 5w、100 回合、每回合 650 步。ACT 100k model.safetensors SHA-256 `6f25516e443d42a8f4a7e6273dd829ea39655dd839a6270892ed1083032c969b`。加载原有 preprocessor、ACT、postprocessor 后，CUDA 零观测单步输出形状及有限值检查通过。实测输出如下。

```text
Loading weights from local directory
BOOT_OK CUDA NVIDIA GeForce RTX 4060 Ti torch.Size([1, 39])
```

此项仅证明 GPU 启动与推理。额外的直接入口、缺镜像兜底、旧容器清理和 Bash exec 复验另记。
