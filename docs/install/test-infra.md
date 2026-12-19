# Building Test Infrastructure

## Prerequisites

### Debian-based

```sh
apt install python3 python3-dev python3-venv python3-pip e2fsprogs f2fs-tools 
```

### RedHat-based
```sh
dnf install python3 python3-devel python3-pip e2fsprogs f2fs-tools
```

## Building

> - Test infrastructure only needs to be built once unless CFFI modules
> are modified.
> - This tutorial assumes the eVFS kernel source was downloaded at `$HOME/dev/evfs`
> and the kernel was installed and running currently.

1. Create and activate a python virtual environment

   ```sh
   cd $HOME/dev/evfs/test
   python3 -m venv .venv
   source .venv/bin/activate
   ```

2. Install test dependencies

   ```sh
   python3 -m pip install -r requirements.txt
   ```

3. Build the test cases

   ```sh
   python3 -m pip install -e .
   ```

4. Run a test case. In this example we test a block allocation in ext4

   ```sh
   python3 unit/ext4/balloc.py
   ```

   Alternatively, you can use pytest

   ```sh
   pytest unit/ext4/balloc.py -v -s
   ```

