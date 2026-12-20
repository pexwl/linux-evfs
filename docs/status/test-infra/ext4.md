# EXT4 Test Cases

\* <font color="red">**M**</font>: *Test in bash script is ready but needs migration*

- [ ] extent allocation
	- [x] one free block
	- [ ] one used block
	- [ ] extent with all blocks freed
	- [ ] extent with at least one blocks used
- [ ]	extent free
	- [ ] one free block
	- [ ] <font color="red">**M**</font> one block used by eVFS
	- [ ] one block not used by eVFS
	- [ ] extent with at least one blocks not owned by eVFS
	- [ ] extent with all blocks owned by eVFS
- [ ] inode allocation
	- [ ] <font color="red">**M**</font> free
	- [ ] used
- [ ] inode free
	- [ ] free
	- [ ] <font color="red">**M**</font> used by eVFS
	- [ ] not used by eVFS
- [ ] free block iterate
- [ ] free inode iterate
- [ ] <font color="red">**M**</font> direntry add 
- [ ] <font color="red">**M**</font> direntry delete
- [ ] <font color="red">**M**</font> direntry read
- [ ] dentry update
- [ ] dentry iterate
- [x] iversion: verify change condition (for optimistic concurrency control in inode map)
	- [x] mtime changed && iversion is queried => iversion changed
- [ ] inode map (a.k.a extent swap)
	- [ ] swap extents with 1 extent in target
	- [ ] <font color="red">**M**</font> swap extents that spans 2 inclusive separate extents in target
	- [ ] swap extents that spans the entire range of 2 separate extents in target
	- [ ] atomicity with unchanged iversion: swap an extent in a file while verifying if content changes (needs migration)
	- [ ] atomicity with changed iversion: shoud fail
	- [ ] <font color="red">**M**</font> concurrency: 2 swappers should be sequentialized

