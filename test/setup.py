import os
import os.path as fs
from setuptools import setup

base = fs.abspath(fs.dirname(fs.realpath(__file__)))
os.makedirs(f"{base}/shared/evfs", exist_ok=True)

setup(
    cffi_modules=[
        "build_cffi.py:libc_builder",
        "build_cffi.py:ext4_evfs_builder",
        "build_cffi.py:f2fs_evfs_builder"
    ],
)

