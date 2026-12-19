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

1. Download the linux source archive linux-6.8.0 from [kernel.org](kernel.org). Put the source code archive in ~/dev. (You can put it anywhere you like, but we would use this path for this tutorial)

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
   cd $HOME/dev
   git clone https://github.com/pexwl/linux-evfs.git
   ```

4. Copy them into kernel

   ```sh
   LINUX_SRC=../linux-6.8
   rsync -av --exclude={'.*.swp','.*.swo'} linux-6.8/* $LINUX_SRC/.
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

   > You may need to add `sudo` before the install command if you do not have permission to install the kernel.

   ```sh
   make headers_install INSTALL_HDR_PATH=/usr
   make install
   ```
   
   Before building and running test cases, please reboot and check the latest kernel build and installation is successful.


## Reference(s)
- [KernelBuild - Linux Kernel Newbies](https://kernelnewbies.org/KernelBuild)

