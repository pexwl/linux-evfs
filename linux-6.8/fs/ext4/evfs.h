#include <linux/fs.h>

#ifndef EXT4_EVFS_KERN
#define EXT4_EVFS_KERN

long ext4_evfs_inode_alloc_gbl(struct super_block *);
long ext4_ioctl_evfs(unsigned int, struct inode *, struct super_block *, unsigned long);

#endif

