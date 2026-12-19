# Welcome

Welcome to the linux-evfs wiki!

## Start here

* Installation
  * [eVFS Linux kernel](install/evfs.md)
  * [Test Infrastructure](install/test-infra.md)

* Design
  * [Test Infrastructure](design/test-infra.md)
  * [Temporary Block and Inode Tracking](design/tblk+tino.md)
  * eVFS Interface
    * [EXT4 eVFS](design/evfs/ext4.md)
    * [F2FS eVFS](design/evfs/f2fs.md)
    * [Generic eVFS](design/evfs/generic.md)

* Component Specific Status
  * [Testing Infrastructure](status/test-infra/index.md)
    * [EXT4](status/test-infra/ext4.md)
    * [F2FS](status/test-infra/f2fs.md)
  * [Temporary Block and Inode Tracking](status/tblk+tino.md)
  * [eVFS Interface](status/evfs/index.md)
    * [EXT4 eVFS](status/evfs/ext4.md)
    * [F2FS eVFS](status/evfs/f2fs.md)
    * [Generic eVFS](status/evfs/generic.md)

## Some useful tutorials

### Debugging the Kernel
* [Turning on Kernel Flags](https://www.kernel.org/doc/html/v6.8/dev-tools/kgdb.html)
* [Debugging with QEMU](https://www.redhat.com/zh-tw/blog/debugging-kernel-qemulibvirt)

### Building the kernel without an VM
Building linux kernel from source inside an VM can feel sluggish and debugging kernel via KGDB over an SSH session can clutter your view of the source code. Luckily, hypervisors like QEMU can boot a kernel image directly while mounting a disk image that holds the userspace environment. Below are reference guides on settings up this workflow with QEMU.

> - **Caution**: Do not copy and run every command in these tutorials as-is. Some commands may target a different CPU architecture or install unwanted binaries on your machine.
> - Even when building on a non-Linux host OS, you still must enable EXT4, F2FS and eVFS
> in the kernel configuration to test it.

* Building the Kernel
  * Linux: [eVFS Linux Kernel](install/evfs.md)
  * MacOS: [Buliding-linux-on-macos-natively](https://seiya.me/blog/building-linux-on-macos-natively)
  * Windows users should run a Linux VM or WSL2

* Creating a disk image that holds a userspace environment
  1. Create a disk image with `truncate` and `mkfs.ext4`
  2. Populate the userspace root filesystem (for example, using [debootstrap](https://wiki.debian.org/Debootstrap) on Debian/Ubuntu, `dnf --installroot` on RedHat-based distros, or a prebuilt/Buildroot rootfs)

* [Booting kernel with QEMU](https://qemu-project.gitlab.io/qemu/system/linuxboot.html)

