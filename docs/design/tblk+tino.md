# Temporary Block and Inode Tracking

## Rationale

During eVFS **inode** allocation, the inode is grabbed by the kernel itself with `i_ncount == 1`. The new inode is not linked to any directory entry, hence its `i_nlink == 0`. To avoid a link count consistency issue and to maintain the idea that eVFS inode should be temporary, eVFS mimics a temporary inode by adding the inode to the orphan list and making it linkable.

When the device is unmounted, VFS expects the orphan inode list to be empty. To comply with it, eVFS needs its own tracking of allocated inodes so it can free them before unmounting.

eVFS **block** allocation also needs similar mechanism to avoid a leaked block consistency issue. But VFS does not offer any 'orphaned block' mechanism. To resolve this, eVFS creates an orphaned inode during mount to allow it to link to any block eVFS creates. In the later part of this document, we will refer to it as the **global inode**. The global inode is the single source of truth that maps eVFS allocated blocks, and the state is journaled and recovered by the file system like any other inode.

## Tracking Inodes

source code:

- `fs/evfs/tino.c`: helpers that initialize, finalize, track and untrack eVFS inodes.
- `include/linux/evfs.c`: structure definition for the temporary inode tracking structure.

### Data Structure

The orphan table is a fixed-size chained hash table built on the kernel's
`<linux/hashtable.h>` helpers. It has `2^TINO_HTBL_BITS` buckets, and each entry is keyed by inode number. Each tracked inode embeds an `hlist_node` in `struct inode`, so tracking an inode requires no additional allocation. An operation hashes its key to a bucket, takes that bucket's lock, and then modifies or walks only that chain. Insertion is O(1); lookup and removal are O(1) on average while the number of entries stays close to the number of buckets.

The helpers in `<linux/hashtable.h>` provide no synchronization, so we create our own structure for a bucket. Each bucket is a small structure holding the chain head (`hlist_head`) together with the spinlock that protects it:

```c
struct evfs_ht_bucket {
    spinlock_t lock;
    struct hlist_head head;
} ____cacheline_aligned_in_smp;
```

We chose per-bucket locks over a single table-wide lock because operations on different temporary inodes are independent. With one lock, every create and
free would serialize; with per-bucket locks, two operations contend only when
their keys hash to the same bucket.

Each bucket is aligned to a cache line on SMP builds. Without this, several buckets would share one line, and a CPU taking one bucket's lock would invalidate that line for CPUs working on neighbouring buckets (false sharing), reintroducing contention between operations that are logically independent. 

The overall tracker structure is defined as:

```c
struct evfs_tino_tracker {
    struct evfs_ht_bucket tbl[1 << TINO_HTBL_BITS];
};
```

### Life Cycle

1. **Mount:** eVFS creates a hashtable on the superblock info struct and initialize all bucket locks.
2. **Creation:** When a temporary inode is allocated, it is added to the table.
3. **Voluntary free:** When the inode is freed from the `evfs_inode_free`, it is removed from the table. Note that linking an eVFS created inode to a directory entry does NOT remove it from the table unless the `evfs_inode_free` is called after.
4. **Unmount:** `put_super` walks every bucket with `hash_for_each_entry_safe`, removes each remaining entry, and releases the inode. After this pass the table is empty.

### Implementations

```c
int evfs_tino_hold(struct evfs_tino_tracker * tracker, struct inode * ino)
```
Insert a newly created temporary inode.

If the specified inode is already added to the table, return `-EEXIST`, else insert and return 0.

---

```c
int evfs_tino_release(struct evfs_tino_tracker * tracker, unsigned long inode_num)
```
Remove an inode from the tracking structure.

If the specified inode is not added to the table, return `-ENOENT`, else delete and return 0.

---

```c
void evfs_tino_tracker_init(struct evfs_tino_tracker * tracker)
```
Initialize every bucket at mount

---

```c
void evfs_tino_tracker_final(struct evfs_tino_tracker * tracker)
```
Release every entry in the inode tracking structure at unmount


### Limitation and planned change

The table never resizes, but the number of live temporary inodes has no upper bound. Average chain length is n / 2^`TINO_HTBL_BITS` for $n$ tracked inodes, so under a workload that creates many temporary inodes, lookups and removals degrade from O(1) toward O(n), and each bucket lock is held for longer.

We therefore plan to move to the kernel's resizable hash table, `<linux/rhashtable.h>`. It grows and shrinks automatically with the number of entries, which keeps chains short at any load. It also supplies its own concurrency control (lock-free lookups under RCU and per-bucket locking for updates), so our separate lock array would be removed.

Because the table is hidden behind the interface above, the change is confined to the implementation of those four functions and to the embedded node type (`hlist_node` becomes `rhash_head`). The one behavioural change is that lookups would run under RCU, so a tracked inode's memory must be freed after an RCU grace period, not immediately.

## Tracking Blocks

source code:

- `fs/evfs/tblk.c`: helper functions that initialize, finalize the global inode. The actual track and untrack functions are implemented in file-system specific eVFS files because each file-system link blocks to an inode differently. 
- `include/linux/evfs.c`: structure definition for the temporary block tracking structure. 

### Data structure

The tracking structure is the global inode's native mapping. eVFS will allocate an orphan inode if it finds a free inode on mount, then hold a pointer to it with `((struct evfs_tblk_tracker *) (tracker))->global_inode`. Note the global inode is not added to the temporary inode tracker to avoid eVFS users freeing the global inode.

```c
struct evfs_tblk_tracker {
    struct inode * global_inode;
};
```

- **ext4:** the inode's extent tree, keyed by logical block. One allocation
  is one extent.
- **f2fs:** the block-address slots of the inode's node tree (the inode
  block, direct node blocks, and indirect and double-indirect node blocks).
  One allocation of $N$ blocks occupies $N$ consecutive slots.

An allocation is passed between eVFS and the file system as a descriptor:

```c
struct evfs_ext {
    unsigned long long lblk;   /* logical start in the global inode */
    unsigned long long pblk;   /* physical start */
    unsigned long long len;    /* length in blocks */
};
```

The descriptor is only an argument; it is not stored after the call returns. If the call is successful, the user-space program is responsible for recording the logical address mapped to the given physical address.

### Implementation

```c
int FS_evfs_ext_track(struct evfs_tblk_tracker * tracker, struct evfs_ext * ext)
```
Maps specified range into the global inode, and writes the chosen logical start to `ext->lblk`.

Finds a possible logical range in the global inode to map the physical blocks. If logical addresses of the global inode is used up, this operation will fail with `-ENOSPC`.

If a physical address in the extent is already tracked, blocks will not be mapped and the operation will fail with `-EEXIST`.

---

```c
int FS_evfs_ext_list(struct evfs_tblk_tracker * tracker, struct evfs_ext * ext, unsigned long len)
```
[DEBUG-ONLY] list all the extents that are mapped to the global inode.

Writes at most len entries into the ext array which will be copied to user-space. If user-space didn't allocate enough memory to store sufficient entries, returns `-EFAULT`.

---

```c
int FS_evfs_ext_untrack(struct evfs_tblk_tracker * tracker, struct evfs_ext * ext)
```
Remove a mapped range from the global inode, and writes the removed physical block extent start address to `ext->pblk`.

if the range is not mapped, returns `-ENOENT`.

---

```c
void evfs_tblk_tracker_init(struct evfs_tblk_tracker * tracker)
```
Allocate the global inode and holds it to the tracker on mount.

if fails, the tracker inode will be a `NULL` pointer, Subsequent eVFS block operations will not be allowed.

---

```c
void evfs_tblk_tracker_final(struct evfs_tblk_tracker * tracker)
```
Release the global inode.

\* functions beginning with `FS` utilizes its own file system mechanism to add/list/remove blocks from the global inode. For example, EXT4's implementation utilizes its extent tree helpers and F2FS implementation uses direct indexing for logical block addresses.

### Lifecycle

1. **Mount:** eVFS creates the global inode as an orphaned inode with no blocks.
2. **Allocate:** `evfs_ext_track` maps the new blocks into the global inode and returns the logical start, which user space keeps as its handle.
3. **Free:** `evfs_ext_untrack` checks the range with the native lookup and unmaps it.
4. **Swap:** The range is checked the same way, then exchanged into the target inode, physical range in global inode will be swapped with the ones in the specified inode.
5. **Unmount:** Release the global inode with `iput(tracker->global_inode)`.

### Limitation

The global inode can only map as many blocks as the file system allows for a single file. This cap differs by file system: $2^{32}$ blocks on ext4 (16 TiB on 4KB blocks) and about 1 billion blocks on F2FS (3.94 TiB). A pass that stages more than this at once must spread the blocks across multiple temporary inodes or work in batches.

Running `extent-swap` concurrently on disjoint ranges and targets will also serialize. This is expected to be neglibible, since swaps are metadata-only and device throughput dominates. On devices that benefit from concurrent write streams, multiple global inode inode removes the restriction.

