import os
import sys
import cffi
import fcntl
import pytest
import subprocess
import os.path as fs
from shared.env import _LOOP_DEV_
from shared.util import as_root, get_login, setup_login
from shared.fstool import mkfs, fsck
from shared.mnt import mount, unmount
from shared.evfs.ext4 import ffi, lib
from unit.ext4.env import _ENVS_

def setup_module(module):
    setup_login()


def setup_function(function):
    # mkfs
    mkfs("ext4", _ENVS_["img_path"], _ENVS_["img_size"], True, [
        "-b", _ENVS_["blk_size"],
        "-N", _ENVS_["num_inode"]
    ])

    # mount
    uid, gid = get_login()
    with as_root():
        mount("ext4", _ENVS_["img_path"], _ENVS_["mnt_pt"], uid, gid)


def teardown_function(function):
    # unmount
    with as_root():
        unmount(_ENVS_["mnt_pt"])


def test_hello():
    fd = os.open(_ENVS_["mnt_pt"], os.O_RDONLY)

    try:
        with as_root():
            fsck("ext4", _LOOP_DEV_, ["-f", "-n"])

        fcntl.ioctl(fd, lib.EXT4_EVFS_HELLO)
        os.sync()
        with as_root():
            fsck("ext4", _LOOP_DEV_, ["-f", "-n"])
            cproc = subprocess.run(["dmesg"], capture_output=True, text=True)
            ret = cproc.stdout

    finally:
        os.close(fd)

    assert "bad apple" in ret


if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-v", "-s"]))

