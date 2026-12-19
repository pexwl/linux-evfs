# Temporary Inode and Block Tracking

## Inode Tracking

- [x] initialization: initialize the hashtable and per-bucket locks at mount
    - [x] add a hashtable node in VFS inode
    - [x] add temp inode tracker structure to superblock
        - [x] ext4
        - [x] f2fs
    - [x] initialize the tracker on mount
        - [x] ext4
        - [x] f2fs
- [x] finalization: release all eVFS orphaned inode at unmount
- [x] hold: track an inode given a non-NULL pointer to the inode
- [x] release: untrack an inode given its inode number

## Block Tracking

- [x] initialization: allocate the global inode (requires per FS inode alloc + free inode iteration) at mount
    - [x] add temp block tracker structure to superblock
        - [x] ext4
        - [x] f2fs
    - [x] initialize the tracker on mount
        - [x] ext4
        - [x] f2fs
- [x] finalization: release the global inode at unmount
- [ ] (DEBUG ONLY) list all extents in the global inode
    - [ ] ext4
    - [ ] f2fs
- [ ] track an extent: add ext4 extent to global inode
    - [ ] ext4
    - [ ] f2fs
- [ ] untrack an extent: remove ext4 extent to global inode
    - [ ] ext4
    - [ ] f2fs

