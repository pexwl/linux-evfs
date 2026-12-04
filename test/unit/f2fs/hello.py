import os
import sys
import fcntl
import pytest
import subprocess
from shared.util import as_root 
from shared.fstool import fstool, fsck
from shared.evfs.f2fs import lib
from unit.f2fs.env import _ENVS_

def test_hello(fn_st):
    next(fn_st)
    with as_root():
        fsck("f2fs", _ENVS_["img_path"], ["--dry-run"])

    next(fn_st)
    fd = os.open(_ENVS_["mnt_pt"], os.O_RDONLY)
    try:
        fcntl.ioctl(fd, lib.F2FS_EVFS_HELLO)
    finally:
        os.close(fd)

    next(fn_st)
    with as_root():
        fsck("f2fs", _ENVS_["img_path"], ["--dry-run"])
        cproc = subprocess.run(["dmesg", "-c"], capture_output=True, text=True)
        ret = cproc.stdout

    assert "bad apple" in ret


if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-v", "-s"]))

