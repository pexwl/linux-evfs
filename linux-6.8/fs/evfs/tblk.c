#include <linux/types.h>
#include <linux/evfs.h>
#include <linux/hashtable.h>

long evfs_tblk_tracker_init(struct super_block * sb,
		evfs_inode_alloc_gbl alloc, struct evfs_tblk_tracker * tracker)
{
	long ret = alloc(sb);
	return ret;
}

void evfs_tblk_tracker_final(struct evfs_tblk_tracker * tracker)
{
	iput(tracker->global_inode);
}
