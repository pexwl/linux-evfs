import os
import pwd
import sys
import stat
import shutil
import subprocess
import os.path as fs
from contextlib import contextmanager
from . import proj

def prerr(buffer):
    print(buffer, file=sys.stderr)


def fexist(path):
    return fs.exists(path) and fs.isfile(path)


def bexist(path):
    return fs.exists(path) and stat.S_ISBLK(os.stat(path).st_mode)


def normpath(rel):
    rel = fs.normpath(rel)
    if rel.split("/")[0] == "." * 2:
        return "."

    return rel


def rerun_as_root(env):
    if os.getuid() == 0:
        return

    pargs = []
    psudo = shutil.which("sudo")
    if psudo is None:
        psu = shutil.which("su")
        if psu is None:
            prerr("'sudo' and 'su' not found")
            sys.exit(1)
        
        pargs.extend([psu, "-m", "-c"])
    else:
        pargs.extend([psudo, "-E"])

    pargs.extend([sys.executable] + sys.argv)
    os.execve(pargs[0], pargs, env)


@contextmanager
def as_root():
    if os.geteuid() == 0:
        yield
        return

    uid = os.geteuid()
    gid = os.getegid()

    try:
        os.seteuid(0)
        os.setegid(0)
        yield
    finally:
        os.setegid(gid)
        os.seteuid(uid)


def run_ss(name, env):
    path = proj._BASE_ + "/shared/scripts/" + normpath(name)
    if not fexist(path):
        raise FileNotFoundError(f"'{name}' not found")

    pbash = shutil.which("bash")
    if pbash is None:
        raise FileNotFoundError("'bash' not found")

    pargs = [pbash, path]
    uid, gid = os.geteuid(), os.getegid()

    with as_root():
        cproc = subprocess.run(pargs, env=env, user=uid,
                    group=gid, extra_groups=[])

    return cproc.returncode


def get_login():
    uid, gid = os.environ.get("TEVFS_USER"), os.environ.get("TEVFS_GROUP")
    if uid is None or gid is None:
        raise RuntimeError("UID or GID not passed")

    return uid, gid


def setup_login():
    uid, gid = os.getuid(), os.getgid()
    rerun_as_root({
        "TEVFS_USER": str(uid),
        "TEVFS_GROUP": str(gid)
    })
    uid, gid = get_login()
    os.setegid(int(gid))
    os.seteuid(int(uid))

