#!/bin/bash
set -eu
here=$(cd "$(dirname "$0")" && pwd)
docker run --rm --network none --entrypoint /usr/bin/python3 \
  --device=/dev/dxg -v /usr/lib/wsl:/usr/lib/wsl:ro \
  -v /tmp/.X11-unix:/tmp/.X11-unix:ro -v "$here/probe_glx.py:/probe.py:ro" \
  -e DISPLAY=:0 -e LD_LIBRARY_PATH=/usr/lib/wsl/lib \
  -e GALLIUM_DRIVER=d3d12 -e MESA_D3D12_DEFAULT_ADAPTER_NAME=NVIDIA \
  -e LIBGL_DEBUG=verbose kuavo_opensource_mpc_wbc_img:0.6.1-gpu /probe.py
