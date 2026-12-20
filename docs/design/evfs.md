# eVFS Interface

> - IOCTL parameters such as `struct super_block * sb` and `struct inode * ino` are omitted for brevity, but may be referenced in implementation using `...`
> - The `args` parameter is of type `struct <function>_args *` for brevity unless a different type is specified.
> - <font color="forestgreen">**D**</font>: A filesystem-dependent eVFS implementation accepts the same parameters as noted
> unless the feature is not available in the file system (for example, iversion
> in F2FS)
> - <font color="steelblue">**I**</font>: A filesystem-independent eVFS implementation only accepts the same 
> parameters documented

---

## <font color="forestgreen">**D**</font> Extent Allocation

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

If a physical block is already marled as used, this operation fails with `-EEXISTS`.

If allocation is successful, it will map the allocated physical block with a possible logical address range. This may fail if the all logical addresses in gloabl inode are used. But mapping should not fail with `-EEXISTS` because it's blocked after the actual allocation (e.g. `test_and_set_bit` in ext4).

If a journal operation or any help function fails, its error will be passed on.

---

## <font color="forestgreen">**D**</font> Extent Free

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

---

## <font color="forestgreen">**D**</font> Extent List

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

long evfs_ext_list(..., args);
```

List as most `max_num_exts` of virtual extents stored at the inode `ino_num`.
<!--TODO: behaviour description + return value (error or 0) -->

---

## <font color="forestgreen">**D**</font> Extent Map

```c
struct evfs_mapping {
    unsigned long long dst;
    unsigned long long src;
    unsigned long long len;
}
```

```c
struct evfs_ext_map_args {
    struct {
        struct evfs_mapping * mp;
        unsigned long long gen;
    } in;
    struct {} out;
}
```

The eVFS mapping structure contains 2 logical block addresses: `dst` is the logical block address of the target inode, `src` is the logical block address of the global inode.


```c
int evfs_extent_map(..., args)
```
Swap the physical block address range mapped by `mp->dst` and `mp->len` of the target inode with that of global inode corresponding to `mp->src` and `mp->len`.

A successful call to this function returns 0.

If the logical range is not used by the global inode, this operation fails with `-EEXISTS`.

If `gen != gen`, the inode's data is changed, and the operation fails with `-EAGAIN`. EXT4 implementation uses `iversion` and F2FS implementation uses `mtime`.

It will use `evfs_ext_untrack` to remove the blocks from the global inode before swapping the physical address into the target inode, and use `evfs_ext_track` to insert the blocks with which the swap replaces, to the global inode.

If a journal operation or any helper function fails, its error will be passed on.

---

## <font color="forestgreen">**D**</font> Free Space Iteration

```c
struct evfs_fsp_iter_args {
	struct {
		unsigned long long start;	
	} in;
	struct {
		unsigned long long block;	
		unsigned long long length;	
	} out;
};
```

```c
long evfs_fspace_iter(..., struct evfs_fsp_iter_args * args)
```

Find largest contiguous free phyiscal blocks starting at `start` inclusive.
<!--TODO: behaviour description + return value (error or 0) -->

---

## <font color="forestgreen">**D**</font> Inode Allocation

```c
long evfs_inode_alloc(..., unsigned long iindex);
```

Allocate an inode at the specified inode number `iindex`
<!--TODO: behaviour description + return value (error or 0) -->

---

## <font color="forestgreen">**D**</font> Inode Free

```c
long evfs_inode_free(..., unsigned long iindex)
```

Untrack an inode at the specified inode number `iindex` from eVFS.

After a successful untracking, the lifecycle of the inode is managed only by VFS if its link count `i_nlink` or reference count `i_count` is greater than 0 before it's untracked from eVFS.

<!--TODO: behaviour description + return value (error or 0) -->

---

## <font color="forestgreen">**D**</font> Used Inode Iteration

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

## <font color="forestgreen">**D**</font> Dentry Add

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

long evfs_dentry_add(..., args);
```

Add a directory entry pointing to `child_ino_num` into a directory inode with `parent_ino_num`.
<!--TODO: behaviour description + return value (error or 0) -->

---

## <font color="forestgreen">**D**</font> Dentry Delete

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

long evfs_dentry_del(..., args);
```

Delete a directory entry with `name` from the directory inode specified by `dir_ino_num`.
<!--TODO: behaviour description + return value (error or 0) -->

---

## <font color="forestgreen">**D**</font> Dentry Update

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

long evfs_dentry_update(..., args);
```

Update the directory entry `target_dir_index` of the directory inode `dir_ino_num` to point to the new inode `new_ino_num`.
<!--TODO: behaviour description + return value (error or 0) -->

---

## <font color="forestgreen">**D**</font> Dentry Read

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

long evfs_dentry_read(..., args);
```

Read the directory entry `target_dir_index` of the directory inode `dir_ino_num` and copy every field in a FS-specific dentry to the `out` field.
<!--TODO: behaviour description + return value (error or 0) -->


