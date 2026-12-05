import os
import sys
import fcntl
import pytest
from shared.env import _LOOP_DEV_
from shared.util import as_root, run_ss 
from shared.fstool import fstool, fsck, syncfs, fsfreeze, fsunfreeze
from shared.evfs.f2fs import lib
from unit.f2fs.env import _ENVS_


def test_ialloc_free(fn_st):
    ino_num = 5
    next(fn_st)

    with as_root(): 
        fsck("f2fs", _ENVS_["img_path"], ["--dry-run"])
        ret = fstool("dump.f2fs", _ENVS_["img_path"], ["-i", hex(ino_num)])

    assert "Node ID [0x0:0] is inode" in ret 
    next(fn_st)

    fd = os.open(_ENVS_["mnt_pt"], os.O_RDONLY)
    try:
        fcntl.ioctl(fd, lib.F2FS_EVFS_INO_ALLOC, ino_num)
        with as_root():
            fsfreeze(_ENVS_["mnt_pt"])
            run_ss("bdevfbuf.sh", {"TARGET": _LOOP_DEV_})
            try:
                fsck("f2fs", _ENVS_["img_path"], ["--dry-run"])
                ret2 = fstool("dump.f2fs", _ENVS_["img_path"], ["-i", hex(ino_num)])

            finally:
                fsunfreeze(_ENVS_["mnt_pt"])

    finally:
        os.close(fd)

    assert f"Node ID [{hex(ino_num)}:{ino_num}] is inode" in ret2
    next(fn_st)         
                        

if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-v", "-s"]))

