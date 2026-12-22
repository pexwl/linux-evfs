# EXT4 eVFS Implementation 

- [x] iversion read `ext4_evfs_iver`
- [ ] extent alloc `ext4_evfs_extent_alloc`
	- [ ] block allocation `ext4_evfs_block_alloc` <text color="red">need to reject bigalloc mode</text>
	- [x] find a contiguous space to allocate the extent of the required length
- [ ] extent free `ext4_evfs_extent_free`
	- [x] block free `ext4_evfs_block_free`
	- [ ] freeing an extent: extent free is not supported, but we can free contiguous block using block free
- [ ] free block iteration `ext4_evfs_fspace_iter`: need to use this helper `find_inode_bit`
- [x] inode allocation `ext4_evfs_inode_alloc`
- [x] inode free `ext4_evfs_inode_free`
- [x] dentry add `ext4_evfs_dentry_add`: link an inode to a directory
- [x] dentry delete `ext4_evfs_dentry_delete`: unlink an inode from a directory
- [ ] dentry update `ext4_evfs_dentry_update`: atomically swap an inode with the specified inode
	- [ ] NOTE: this function needs a rewrite: need to modify the page cache (bring it in if dentry not cached), and let ext4 write backs. Current implementation 1. only reads block 0 of a dir inode and so iterating over dentries can miss target; 2. doesn't check if the name already exists in the directory entries; 3. risks a race condition by by-passing page cache.
- [x] dentry read `ext4_evfs_dentry_read`: list all the directory entries of a directory inode
- [ ] dentry iterate `ext4_evfs_dentry_iterate`
- [x] extent read `ext4_evfs_extent_read`: list all the extents of an inode
- [ ] extent swap `ext4_evfs_extent_swap`
	- [x] swap extent given by user (needs migration to using the global inode)
	- [ ] grab blocks from global inode instead of from any used blocks
	- [ ] store blocks back in the global inode

