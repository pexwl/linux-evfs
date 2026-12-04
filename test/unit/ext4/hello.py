import os
import sys
import fcntl
import pytest
import subprocess
from shared.util import as_root 
from shared.fstool import fstool, fsck
from shared.evfs.ext4 import lib
from unit.ext4.env import _ENVS_

def test_hello(fn_st):
    next(fn_st) # test before mount
    with as_root():
        fsck("ext4", _ENVS_["img_path"], ["-f", "-n"])

    next(fn_st) # test when mounted
    fd = os.open(_ENVS_["mnt_pt"], os.O_RDONLY)
    try:
        fcntl.ioctl(fd, lib.EXT4_EVFS_HELLO)
    finally:
        os.close(fd)

    next(fn_st) # test after unmount
    with as_root():
        fsck("ext4", _ENVS_["img_path"], ["-f", "-n"])
        cproc = subprocess.run(["dmesg", "-c"], capture_output=True, text=True)
        ret = cproc.stdout

    assert "bad apple" in ret


if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-v", "-s"]))

