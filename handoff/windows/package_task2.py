"""Build a Task 2 ZIP from the v1.1 image or an independently tagged derivative."""

import argparse
import ast
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import zipfile


TAG = "shenzhi01_task2:latest"
MENU = "/root/letools-learning/kuavo_deploy/eval.py"


def docker(*args):
    return subprocess.check_output(["docker", *args], text=True).strip()


def align_menu(path):
    """Keep each menu label paired with its existing dispatch branch."""
    source = path.read_text(encoding="utf-8")
    entries = source.splitlines(keepends=True)
    dagger, = [i for i, line in enumerate(entries) if line.lstrip().startswith('("dagger",')]
    auto, = [i for i, line in enumerate(entries) if line.lstrip().startswith('("auto_test",')]
    if auto + 1 == dagger and 'elif sub_choice == "3":\n            start_task(["python3", str(auto_test)' in source:
        return
    if auto != dagger + 1 or 'elif sub_choice == "4":\n            start_task(["python3", str(auto_test)' not in source:
        raise ValueError("Unexpected eval.py menu, check the source image")
    entries[dagger], entries[auto] = entries[auto], entries[dagger]
    source = "".join(entries)
    branch3 = source.index('        elif sub_choice == "3":')
    branch4 = source.index('        elif sub_choice == "4":', branch3)
    branch5 = source.index('        elif sub_choice == "5":', branch4)
    dagger_body = source[branch3:branch4].replace('sub_choice == "3"', 'sub_choice == "4"', 1)
    auto_body = source[branch4:branch5].replace('sub_choice == "4"', 'sub_choice == "3"', 1)
    updated = source[:branch3] + auto_body + dagger_body + source[branch5:]
    ast.parse(updated)
    path.write_text(updated, encoding="utf-8")


def prepare_image(base, folder):
    original = docker("image", "inspect", "-f", "{{.Id}}", base)
    container = docker("create", "--platform", "linux/amd64", original)
    try:
        menu = folder / "eval.py"
        docker("cp", f"{container}:{MENU}", str(menu))
        align_menu(menu)
        docker("cp", str(menu), f"{container}:{MENU}")
        return docker("commit", "--change", "ENV BASH_ENV=/opt/task2-env.sh",
                      "--change", 'ENTRYPOINT ["/ros_entrypoint.sh"]',
                      "--change", 'CMD ["bash"]', container)
    finally:
        docker("rm", container)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", help="Dedicated source tag or image ID, preserved during export")
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.output.exists() or args.base in (TAG, TAG.split(":")[0]):
        parser.error("Use a new output path and a separate base image tag")
    launcher = Path(__file__).with_name("run_with_gpu.sh").read_text(encoding="utf-8")
    subprocess.run(["bash", "-n"], input=launcher, text=True, check=True)
    with tempfile.TemporaryDirectory(dir=args.output.parent) as folder:
        work = Path(folder)
        candidate = prepare_image(args.base, work)
        docker("tag", candidate, TAG)
        partial = work / "bundle.zip"
        with zipfile.ZipFile(partial, "w", compression=zipfile.ZIP_STORED) as bundle:
            with bundle.open("image.tar", "w", force_zip64=True) as tar:
                with subprocess.Popen(["docker", "save", TAG], stdout=subprocess.PIPE) as export:
                    shutil.copyfileobj(export.stdout, tar, 8 * 1024**2)
                    if export.wait():
                        raise RuntimeError("docker save failed")
            script = zipfile.ZipInfo("run_with_gpu.sh")
            script.create_system = 3
            script.external_attr = 0o100755 << 16
            bundle.writestr(script, launcher)
        if docker("image", "inspect", "-f", "{{.Id}}", TAG) != candidate:
            raise RuntimeError("Image tag changed during export")
        os.link(partial, args.output)
    print(args.output, args.output.stat().st_size, candidate)


if __name__ == "__main__":
    main()
