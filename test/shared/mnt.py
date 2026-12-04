import os
import sys
import subprocess
from . import util, env

def mount(fs, img_path, mnt_pt, uid, gid, force_loop_dev=False, **options):
    if not util.fexist(img_path) and not util.bexist(img_path):
        raise FileNotFoundError(f"'{img_path}' not found")

    if util.run_ss("mkmntpt.sh", {
        "TEVFS_MNT_PT": mnt_pt
    }) != 0:
        raise RuntimeError("create mount point")

    if force_loop_dev or util.fexist(img_path):
        if util.run_ss("ld.attach.sh", {
            "TEVFS_LOOP_DEV": env._LOOP_DEV_,
            "TEVFS_IMG_PATH": img_path
        }) != 0:
            raise RuntimeError("attach disk image to loop device")

    mnt_args = [f"{k}={v}" if v is not None else k for k, v in options.items()]
    pargs = ["mount", "-t", fs]
    pargs.extend(["-o", ",".join(mnt_args)])
    pargs.extend([img_path, mnt_pt])
    cproc = subprocess.run(pargs)
    if cproc.returncode != 0:
        raise RuntimeError(f"mount '{img_path}' at '{mnt_pt}'")

    if util.run_ss("chown.sh", {
        "TARGET": mnt_pt,
        "TEVFS_USER": uid,
        "TEVFS_GROUP": gid
    }) != 0:
        raise RuntimeError("change mount point ownership")


def unmount(mnt_pt):
    if util.run_ss("unmount.sh", {
        "TEVFS_MNT_PT": mnt_pt,
    }) != 0:
        raise RuntimeError("unmount")

