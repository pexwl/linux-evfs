import pytest
from shared.fstool import mkfs 
from shared.util import as_root, get_login, setup_login
from shared.mnt import mount, unmount
from unit.f2fs.env import _ENVS_

# module setup and teardown
@pytest.fixture(scope="module", autouse=True)
def mod_st(request):
    setup_login()
    yield


def steps_generator(): 
    # mkfs
    mkfs("f2fs", _ENVS_["img_path"], _ENVS_["img_size"], [
        "-o", _ENVS_["ovp_ratio"],
        "-f"
    ])

    yield

    # mount
    uid, gid = get_login()
    with as_root():
        mount("f2fs", _ENVS_["img_path"], _ENVS_["mnt_pt"], uid, gid)

    try:
        yield

    finally:
        pass
        # unmount
        # with as_root():
        #     unmount(_ENVS_["mnt_pt"])

    yield


@pytest.fixture(scope="function", autouse=True)
def fn_st(request):
    gen = steps_generator()
    yield gen
    gen.close()

