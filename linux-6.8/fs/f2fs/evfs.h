#include <linux/fs.h>

#ifndef F2FS_EVFS_KERN
#define F2FS_EVFS_KERN

long f2fs_evfs_inode_alloc_gbl(struct super_block *);
long f2fs_ioctl_evfs(unsigned int cmd, struct file * filp, unsigned long arg);

#endif
