import os
import sys
import fcntl
import pytest
from shared.env import _LOOP_DEV_
from shared.util import as_root 
from shared.fstool import fsck, debugfs, syncfs
from shared.evfs.ext4 import lib
from unit.ext4.env import _ENVS_

def test_balloc_free(fn_st):
    blk_no = 2048
    next(fn_st)

    with as_root():
        fsck("ext4", _ENVS_["img_path"], ["-f", "-n"])
        ret = debugfs(_ENVS_["img_path"], ["-R", f"testb {blk_no}"])

    assert "not in use" in ret
    next(fn_st)

    fd = os.open(_ENVS_["mnt_pt"], os.O_RDONLY)
    try:
        fcntl.ioctl(fd, lib.EXT4_EVFS_BLK_ALLOC, blk_no)
        syncfs(fd)
        with as_root():
            fsck("ext4", _LOOP_DEV_, ["-f", "-n"], [4])
            ret2 = debugfs(_LOOP_DEV_, ["-R", f"testb {blk_no}"])

    finally:
        os.close(fd)

    assert "marked in use" in ret2
    next(fn_st)


if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-v", "-s"]))

