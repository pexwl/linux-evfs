# F2FS eVFS Implementation

- [ ] extent alloc `f2fs_evfs_extent_alloc`
	- [ ] block allocation (WIP)
	- [x] find a contiguous space to allocate the extent of the required length
	- [ ] patch the gc so it recognized the global inode and never tries to unpinned it during foreground GC
- [ ] extent free `f2fs_evfs_extent_free`
- [ ] free block iteration `f2fs_evfs_fspace_iter`
- [x] inode allocation `f2fs_evfs_inode_alloc`
- [ ] inode free `f2fs_evfs_inode_free` (WIP)
- [ ] dentry add `f2fs_evfs_dentry_add`: link an inode to a directory
- [ ] dentry delete `f2fs_evfs_dentry_delete`: unlink an inode from a directory
- [ ] dentry read `f2fs_evfs_dentry_read`: list all the directory entries of a directory inode
- [ ] dentry update `f2fs_evfs_dentry_update`: atomically swap an inode with the specified inode
- [ ] dentry iterate `f2fs_evfs_dentry_iterate`
- [ ] extent read `f2fs_evfs_extent_read`: list all the extents of an inode
- [ ] extent swap `f2fs_evfs_extent_swap`
	- [ ] swap extent given by user
	- [ ] grab blocks from global inode instead of from any used blocks
	- [ ] store blocks back the global inode

