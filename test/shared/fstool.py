import os
import subprocess
from pathlib import Path
from . import util, libc

def fstool(exec, img_path, args=None, retcodes=[0]): 
    if args is None:
        args = []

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


def mkfs(fs, img_path, size, args=None):
    if not util.bexist(img_path):
        if util.run_ss("truncate.sh", {
            "TEVFS_DISK_SIZE": size,
            "TEVFS_IMG_PATH": img_path
        }) != 0:
            raise RuntimeError(f"truncate {img_path}")

    return fstool(f"mkfs.{fs}", img_path, args)


def fsck(fs, img_path, args=None, retcodes=[0]):
    return fstool(f"fsck.{fs}", img_path, args, retcodes)


def debugfs(img_path, args=None):
    return fstool(f"debugfs", img_path, args=args)


def fsfreeze(mnt_pt):
    return fstool(f"fsfreeze", mnt_pt, ["-f"])


def fsunfreeze(mnt_pt):
    return fstool(f"fsfreeze", mnt_pt, ["-u"])


def syncfs(fd):
    if libc.lib.syncfs(fd) != 0:
        err = libc.lib.ffi.errno
        raise OSError(err, os.strerror(err), fd)

