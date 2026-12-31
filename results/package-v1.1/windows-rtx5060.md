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

## 完整入口实测（17:58）

- 两种直接容器命令 python、python3 版本均为 3.12.16，直接 python 运行 script_auto_test.py --help 正常。模拟自有旧容器（带原脚本标签）和标签缺失，缺省启动器实际输出 Loaded image、RUN_OK、CLEANUP_RELOAD_OK、EXEC_OK。再跑 CUDA 脚本得到相同 BOOT_OK 和 FINAL_OK。此处测试了原启动器的 Bash 路径。
- **不建议提交原包。** Mac 实测的菜单 3 在此包调用 dagger，4 才是 auto_test；脚本也不保证已有标签时重载或无终端时保持运行。已从 GitHub 获取并核验 main d87018e 的 package_task2.py 和 run_with_gpu.sh。
- 另有独立阻塞。真实 auto_test 用单局配置，进程持续占满一个 CPU 核，超过 200 秒没有手部命令；第二次对同一入口开启 Python faulthandler，65 秒抓到下列栈。/opt/ros/noetic/lib/python3/dist-packages/rosgraph/roslogging.py 的 findCaller 遍历到根帧未命中时不前进，卡在第一条日志。帮助和 CUDA 单步都未覆盖该分支。临时修复仅在无父栈帧时调用 logging.Logger.findCaller。必须验证实际动作和结算。

```text
Timeout (0:01:05)!
rosgraph/roslogging.py:70 in findCaller
logging/__init__.py:1672 in _log
logging/__init__.py:1539 in info
kuavo_deploy/src/scripts/script_auto_test.py:209 in main
```
