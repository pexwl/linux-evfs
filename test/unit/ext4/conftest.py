import pytest
from shared.fstool import mkfs 
from shared.util import as_root, get_login, setup_login
from shared.mnt import mount, unmount
from unit.ext4.env import _ENVS_

# module setup and teardown
@pytest.fixture(scope="module", autouse=True)
def mod_st(request):
    setup_login()
    yield


def steps_generator(): 
    # mkfs
    mkfs("ext4", _ENVS_["img_path"], _ENVS_["img_size"], [
        "-b", _ENVS_["blk_size"],
        "-N", _ENVS_["num_inode"],
        "-F"
    ])

    yield

    # mount
    uid, gid = get_login()
    with as_root():
        mount("ext4", _ENVS_["img_path"], _ENVS_["mnt_pt"], uid, gid)

    try:
        yield

    finally:
        # unmount
        with as_root():
            unmount(_ENVS_["mnt_pt"])

    yield


# function setup and teardown
@pytest.fixture(scope="function", autouse=True)
def fn_st(request):
    gen = steps_generator()
    yield gen
    gen.close()
