import subprocess
from pathlib import Path
from . import util

def fstool(exec, img_path, args=None, retcodes=[0]): 
    if args is None:
        args = []

    if not util.fexist(img_path) and not util.bexist(img_path):
        raise FileNotFoundError(f"'{img_path}' not found")

    mkfs_obj_dir = Path("/sbin")
    mkfs_plst = list(mkfs_obj_dir.glob(f"{exec}"))
    if len(mkfs_plst) == 0:
        raise FileNotFoundError(f"'{exec}' not found")

    cargs = [mkfs_plst[0]]
    cargs.extend(args)
    cargs.append(img_path)
    cproc = subprocess.run(cargs, capture_output=True, text=True)
    if cproc.returncode not in retcodes:
        util.prerr(cproc.stderr)
        raise RuntimeError(f"run '{exec}' on {img_path}")

    return cproc.stdout


def mkfs(fs, img_path, size, is_file, args=None):
    if is_file:
        if util.run_ss("truncate.sh", {
            "TEVFS_DISK_SIZE": size,
            "TEVFS_IMG_PATH": img_path
        }) != 0:
            raise RuntimeError(f"truncate {img_path}")

    return fstool(f"mkfs.{fs}", img_path, args)


def fsck(fs, img_path, args=None, retcodes=[0]):
    return fstool(f"fsck.{fs}", img_path, args, retcodes)

