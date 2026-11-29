#include <linux/types.h>

#ifndef F2FS_EVFS
#define F2FS_EVFS

struct f2fs_evfs_ext_alloc_args
{
	struct {
		unsigned int pblk;
		unsigned int len;
	} in;
	struct {
		unsigned int lblk;
	} out;
};

struct f2fs_evfs_ext_free_args
{
	struct { /*TODO*/ } in;
	struct { /*TODO*/ } out;
};

#define F2FS_EVFS_HELLO _IO('f', 120)
#define F2FS_EVFS_INO_ALLOC _IO('f', 121)

#define F2FS_EVFS_EXT_ALLOC _IOWR('f', 120, struct f2fs_evfs_ext_alloc_args)

#endif

