# EXT4 Test Cases

\* $\textbf{\color{#3366cc}{M}}$: *Test in bash script is ready but needs migration*

- [ ] extent allocation
	- [x] one free block
	- [ ] one used block
	- [ ] extent with all blocks freed
	- [ ] extent with at least one blocks used
- [ ]	extent free
	- [ ] one free block
	- [ ] $\textbf{\color{#3366cc}{M}}$ one block used by eVFS
	- [ ] one block not used by eVFS
	- [ ] extent with at least one blocks not owned by eVFS
	- [ ] extent with all blocks owned by eVFS
- [ ] inode allocation
	- [ ] $\textbf{\color{#3366cc}{M}}$ free
	- [ ] used
- [ ] inode free
	- [ ] free
	- [ ] $\textbf{\color{#3366cc}{M}}$ used by eVFS
	- [ ] not used by eVFS
- [ ] free block iterate
- [ ] free inode iterate
- [ ] $\textbf{\color{#3366cc}{M}}$ direntry add 
- [ ] $\textbf{\color{#3366cc}{M}}$ direntry delete
- [ ] $\textbf{\color{#3366cc}{M}}$ direntry read
- [ ] dentry update
- [ ] dentry iterate
- [x] iversion: verify change condition (for optimistic concurrency control in inode map)
	- [x] mtime changed && iversion is queried => iversion changed
- [ ] inode map (a.k.a extent swap)
	- [ ] swap extents with 1 extent in target
	- [ ] $\textbf{\color{#3366cc}{M}}$ swap extents that spans 2 inclusive separate extents in target
	- [ ] swap extents that spans the entire range of 2 separate extents in target
	- [ ] atomicity with unchanged iversion: swap an extent in a file while verifying if content changes (needs migration)
	- [ ] atomicity with changed iversion: shoud fail
	- [ ] $\textbf{\color{#3366cc}{M}}$ concurrency: 2 swappers should be sequentialized

