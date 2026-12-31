#!/usr/bin/env bash
set -euo pipefail

image="${1:-shenzhi01_task2:latest}"
name=shenzhi01_task2
archive="$(cd "$(dirname "$0")" && pwd)/image.tar"
test -s "$archive" || { echo "Missing $archive" >&2; exit 1; }

# The event checker preloads the image, then also checks for our load event.
docker load -i "$archive"
image_id=$(docker image inspect -f '{{.Id}}' "$image")
if docker container inspect "$name" >/dev/null 2>&1; then
    owner=$(docker inspect -f '{{.Config.Labels.openlet_task2}}' "$name")
    if [[ "$owner" != "act_5w" ]]; then
        echo "Container name already in use: $name" >&2
        exit 1
    fi
    if [[ $(docker inspect -f '{{.State.Running}}' "$name") == true ]]; then
        [[ $(docker inspect -f '{{.Image}}' "$name") == "$image_id" ]] || exit 1
        if [[ -t 0 && -t 1 ]]; then
            exec docker exec -it "$name" bash
        fi
        exit 0
    fi
    docker rm "$name"
fi

args=(--name "$name" --label openlet_task2=act_5w --gpus all --network host --ipc=host
      -e ROS_MASTER_URI=http://127.0.0.1:11311 -e ROS_IP=127.0.0.1 -e ROBOT_VERSION=400062)
if [[ -t 0 && -t 1 ]]; then
    exec docker run -it "${args[@]}" "$image" bash
fi
# A worker without a terminal starts the policy via a separate docker exec.
exec docker run -d "${args[@]}" "$image" tail -f /dev/null
