# eVFS Interface

> - `ioctl` parameters such as `struct super_block * sb` and `struct inode * ino` are omitted for brevity, but may be referenced in implementation using `...`
> - The `args` parameter is of type `struct <function>_args *` unless a different type is specified.

---

##  Extent Allocation

```c
struct evfs_ext_alloc_args {
    struct {
        unsigned long long phy;
        unsigned long long len;
    } in;
    struct {
        unsigned long long log;
    } out;
}
```

```c
long evfs_extent_alloc(..., args)
```
Allocate the specified physical address range `[phy, phy + len - 1]`.

A successful call to this function returns 0, and `log` will be set to the logical block start address mapped to the physical block address start.

If global inode fails to be initialized (i.e. its value is `NULL`), this operation fails with `-EFAULT`.

If a physical block is already marked as used, this operation fails with `-EEXIST`.

If allocation is successful, it will map the allocated physical block with a possible logical address range. Mapping may fail if the all logical addresses in gloabl inode are used.

If a journal operation or any help function fails, its error will be passed on.

---

##  Extent Free

```c
struct evfs_ext_free_args {
    struct {
        unsigned long long log;
        unsigned long long len;
    } in;
    struct {
        unsigned long long phy;
    } out;
}
```

```c
long evfs_extent_free(..., struct evfs_ext * ext)
```
Free the specified physical address range mapped by `[log, log + len - 1]`.

A successful call to this function returns 0, and `phy` will be set to the logical block address start mapped by the physical start.

If global inode fails to be initialized, this operation fails with `-EFAULT`.

If a physical block inside the extent is already freed, the call fails and returns `-ENOENT`. 

---

##  Extent List

```c
struct evfs_ext_list_args {
	struct {
		unsigned long ino_num;
        unsigned int max_num_exts;
	} in;
	struct {
		struct evfs_ext * vexts;
    } out;
};
```

```c

long evfs_ext_list(..., args)
```

List at most `max_num_exts` of virtual extents stored at the inode `ino_num`.

A successful call to this function returns 0, and `vexts` is a list of maximum of `max_num_exts` virtual extents.

The call fails and returns `-ENOENT` when the inode isn't allocated.

---

##  Extent Swap

```c
struct evfs_ext_swap_args {
    struct {
        unsigned long long dst;
        unsigned long long src;
        unsigned long long len;
        unsigned long long gen;
    } in;
    struct {} out;
}
```

```c
int evfs_extent_swap(..., args)
```
Swap the physical block address range mapped by `dst` and `len` of the target inode with that mapped by `src` and `len` of the global inode.

A successful call to this function returns 0.

If the logical range is not used by the global inode, this operation fails with `-EEXIST`.

If `gen != gen`, the inode's data is changed, and the operation fails with `-EAGAIN`. EXT4 implementation uses `iversion` and F2FS implementation uses `mtime`.

It will use `evfs_ext_untrack` to remove the blocks from the global inode before swapping the physical address into the target inode, and use `evfs_ext_track` to insert the blocks with which the swap replaces, to the global inode.

If a journal operation or any helper function fails, its error will be passed on.

---

##  Free Space Iteration

```c
struct evfs_fsp_iter_args {
	struct {
		unsigned long long start;	
	} in;
	struct {
		unsigned long long block;	
		unsigned long long len;	
	} out;
};
```

```c
long evfs_fspace_iter(..., struct evfs_fsp_iter_args * args)
```

Find the first contiguous free phyiscal blocks starting at `start` inclusive.

The function always return a 0.

A successful call to this function sets `block` and `len` representing the physical extent `[block, block + length - 1]` found.

If none is found, `block` and `len` are both set to 0.

---

##  Inode Allocation

```c
long evfs_inode_alloc(..., unsigned long iindex)
```

Allocate an inode at the specified inode number `iindex` with eVFS.

A successful call to this function allocates the specified inode, tracks the specified inode with the eVFS temporary inode tracker and returns 0.

If the specified inode was already allocated, the call returns `-EEXIST`.

If a journal operation or any helper function fails, its error will be passed on.

---

##  Inode Free

```c
long evfs_inode_free(..., unsigned long iindex)
```

Untrack an inode at the specified inode number `iindex` from eVFS.

A successful call to this function returns 0 and the specified inode will be untracked from eVFS.

After a successful untracking, the lifecycle of the inode is managed only by VFS. If its link count `i_nlink` is 0 and reference count `i_count` drops to 0 after it's untracked from eVFS, the inode is evicted from VFS.

If the specified inode was already freed or was never tracked by eVFS, the call returns `-ENOENT`.

---

##  Used Inode Iteration

```c
struct evfs_inode_iter_args {
	struct {
		unsigned long start;	
	} in;
	struct {
		unsigned long inode;	
	} out;
};
```

```c
long evfs_inode_iter(..., args)
```
Find a used inode starting at `start` inclusive.
<!--TODO: behaviour description + return value (error or 0) -->

---

##  Dentry Add

```c
struct evfs_de_add_args {
	struct {
		unsigned long parent_ino_num;
        unsigned long child_ino_num;
        char * name;
	} in;
	struct {} out;
};
```

```c

long evfs_dentry_add(..., args)
```

Add a directory entry pointing to `child_ino_num` into a directory inode with `parent_ino_num`.
<!--TODO: behaviour description + return value (error or 0) -->

---

##  Dentry Delete

```c
struct evfs_de_del_args {
	struct {
		unsigned long dir_ino_num;
        char * name;
	} in;
	struct {} out;
};
```

```c

long evfs_dentry_del(..., args)
```

Delete a directory entry with `name` from the directory inode specified by `dir_ino_num`.
<!--TODO: behaviour description + return value (error or 0) -->

---

##  Dentry Update

```c
struct evfs_de_update_args {
	struct {
		unsigned long dir_ino_num;
        unsigned int target_dir_index;
        unsgiend long new_ino_num;
	} in;
	struct {} out;
};
```

```c

long evfs_dentry_update(..., args)
```

Update the directory entry `target_dir_index` of the directory inode `dir_ino_num` to point to the new inode `new_ino_num`.
<!--TODO: behaviour description + return value (error or 0) -->

---

##  Dentry Read

```c
struct evfs_de_read_args {
	struct {
		unsigned long dir_ino_number;
        unsigned int target_dir_index;
	} in;
	struct {
		unsigned long ino_num;
        unsigned char file_type;
        unsigned long name_len;
        char * name;
    } out;
};
```

```c
long evfs_dentry_read(..., args)
```

Read the directory entry `target_dir_index` of the directory inode `dir_ino_num` and copy `ino_num`, `file_type`, `name_len` and `name` to the `out` struct.
<!--TODO: behaviour description + return value (error or 0) -->


