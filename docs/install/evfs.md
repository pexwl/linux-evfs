# Building and Installing Linux Kernel with eVFS

## Prerequisites

### Debian-based (Debian, Ubuntu)

```sh
apt install libncurses5-dev gcc make git exuberant-ctags bc libssl-dev rsync
```

### RedHat-based (Fedora, CentOS)

```
dnf install gcc make git ctags ncurses-devel openssl-devel rsync
```

## Building and Installing

1. Download the linux source archive linux-6.8.0 from [kernel.org](https://kernel.org). Put the source code archive in `$HOME/dev`. (You can put it anywhere you like, but we would use this path for this tutorial)
   ```sh
   cd $HOME/dev
   wget https://www.kernel.org/pub/linux/kernel/v6.x/linux-6.8.tar.gz
   ```

2. Extract the source code
   ```sh
   tar -xvf linux-6.8.tar.gz
   ```

3. Download eVFS
   ```sh
   git clone https://github.com/pexwl/linux-evfs.git
   ```

4. Copy them into kernel
   ```sh
   rsync -av --exclude={'.*.swp','.*.swo'} evfs/linux-6.8/* linux-6.8/.
   ```

5. Make the default configuration once
   ```sh
   cd linux-6.8
   make defconfig
   ```

6. Change your configuration
   ```sh
   make nconfig
   ```
   Enable F2FS, EXT4; Find eVFS under the file system menu and enable it

7. Build the kernel
   ```sh
   make
   ```
   or if you are on a multi-processor machine where X is the cores you want to use
   ```sh
   make -jX
   ```

8. Install the kernel
   <br/><br/>
   \* You may need to add `sudo` before the install command if you do not have permission to install the kernel.
   ```sh
   make headers_install INSTALL_HDR_PATH=/usr
   make install
   ``` 
   Before building and running test cases, please reboot and check the latest kernel build and installation is successful.


## Some useful tutorials

### Debugging the Kernel
* [Turning on Kernel Flags](https://www.kernel.org/doc/html/v6.8/dev-tools/kgdb.html)
* [Debugging with QEMU](https://www.redhat.com/zh-tw/blog/debugging-kernel-qemulibvirt)

### Building the kernel without an VM
Building linux kernel from source inside an VM can feel sluggish and debugging kernel via KGDB over an SSH session can clutter your view of the source code. Luckily, hypervisors like QEMU can boot a kernel image directly while mounting a disk image that holds the userspace environment. Below are reference guides on settings up this workflow with QEMU.

> - **Caution**: Do not copy and run every command in these tutorials as-is. Some commands may target a different CPU architecture, read/write to different file path or install unwanted binaries on your machine.
> - Even when building on a non-Linux host OS, you still must enable EXT4, F2FS and eVFS in the kernel configuration to test it.

#### Building the Kernel

* Linux: [eVFS Linux Kernel](evfs.md)
* MacOS: [Building Linux kernel on macOS natively](https://seiya.me/blog/building-linux-on-macos-natively)
* Windows users should run a Linux VM or WSL2

#### Creating a disk image that holds a userspace environment
1. Create a disk image with `truncate` and `mkfs.ext4`
2. Populate the userspace root filesystem (for example, using [debootstrap](https://wiki.debian.org/Debootstrap) on Debian/Ubuntu, `dnf --installroot` on RedHat-based distros, or a prebuilt/Buildroot rootfs)

#### Booting kernel with QEMU

The commands below boot a kernel image with QEMU. Replace `kernel_image` with the built linux kernel at `$HOME/dev/linux-6.8/arch/<ARCH>/boot/Image`, and `rootdisk.img` with the raw disk image file containing the userspace files.

For `x86_64`:
```sh
qemu-system-x86_64 -kernel /path/to/kernel_image -drive file=/path/to/rootdisk.img,format=raw -append "root=/dev/sda"
```

For `arm64`:
```sh
qemu-system-aarch64 -machine virt -kernel /path/to/kernel_image -drive file=/path/to/rootdisk.img,format=raw -append "root=/dev/vda"
```

## Reference(s)
* [KernelBuild - Linux Kernel Newbies](https://kernelnewbies.org/KernelBuild)
* [Direct Linux boot - QEMU documentation](https://qemu-project.gitlab.io/qemu/system/linuxboot.html)


