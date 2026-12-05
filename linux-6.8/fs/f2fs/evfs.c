#include <linux/fs.h>
#include <linux/f2fs_fs.h>
#include <linux/evfs.h>
#include <uapi/linux/evfs/f2fs.h>
#include <linux/math.h>
#include "f2fs.h"
#include "segment.h"
#include "node.h"
#include "evfs.h"

static long f2fs_evfs_inode_track(struct super_block * sb, struct inode * ino)
{
	struct f2fs_sb_info * sbi = F2FS_SB(sb);
	struct evfs_tino_tracker * tracker = &(sbi->s_inode_tracker);
	return evfs_tino_hold(tracker, ino);
}

// TODO: make the inode pinned, and track the inode by linking it to
// ----: `sbi->s_block_tracker.global_inode`
static long f2fs_evfs_inode_track_gbl(struct super_block * sb, struct inode * ino)
{
	(void) sb;
	(void) ino;
	return 0;
}

static long f2fs_evfs_inode_untrack(struct super_block * sb, struct inode * ino)
{
	(void) sb;
	(void) ino;
	return 0;
}


long f2fs_evfs_hello(void);
long f2fs_evfs_extent_alloc(struct super_block *, struct f2fs_evfs_ext_alloc_args *);
long f2fs_evfs_extent_free(struct super_block *, struct f2fs_evfs_ext_free_args *);
long f2fs_evfs_inode_alloc(struct super_block *, nid_t);

/**
 * @brief hello from ext4_evfs
 */
long f2fs_evfs_hello(void)
{
	printk(KERN_INFO "Hello, bad apple!\n");
	return 0;
}

/**
 * @brief allocate an extent with journaling
 */
long f2fs_evfs_extent_alloc(struct super_block * sb, struct f2fs_evfs_ext_alloc_args * args)
{
	(void) sb;
	(void) args;
	return -ENOTTY;
}

/**
 * @brief allocate an inode with journaling
 *
 * NOTE: The inode is by default unencrypted (fscrypt). It iss hard to defragment
 * ----: an encrypted f2fs image because encryption rule is per directory, and 
 * ----: you can't mark an unencrypted file as encrypted after creation.
 *
 * NOTE: f2fs uses compression. EVFS doesn't create a compressed inode, if a
 * ----: compressed inode meeds to be defragmented, link it and mark it as
 * ----: compressed: `chattr +c /path/to/file`
 */
static long __f2fs_evfs_inode_alloc(struct super_block * sb, nid_t iindex, evfs_track_fn track_fn)
{
	struct page * pg;
	long ret = 0, err = 0;
	
	struct f2fs_sb_info * sbi = F2FS_SB(sb);

	// reject reserved inode numbers
	if ((err = f2fs_check_nid_range(sbi, iindex)) < 0) {
		ret = err;
		goto out;
	}

	if (iindex == sbi->node_ino_num || iindex == sbi->meta_ino_num ||
		iindex == sbi->root_ino_num) {
		ret = -EEXIST;
		goto out;
	}

	if (f2fs_sb_has_quota_ino(sbi)) {
		for (int i = 0; i < F2FS_MAX_QUOTAS; i++) {
			if (iindex == sbi->raw_super->qf_ino[i]) {
				ret = -EEXIST;
				goto out;
			}
		}
	}

	// check if the specific nid is free
	struct f2fs_nm_info * nm_i = NM_I(sbi);
	mutex_lock(&(nm_i->build_lock));
	f2fs_down_read(&(nm_i->nat_tree_lock));
	unsigned int nat_offset = NAT_BLOCK_OFFSET(iindex);
	unsigned int nid_offset = iindex - START_NID(iindex);
	if (test_bit_le(nat_offset, nm_i->nat_block_bitmap)) {
		// fast path: nat block is cached
		// volatile unsigned char * volatile dfnidbm =
		//	nm_i->free_nid_bitmap[nat_offset];
		if (!test_bit_le(nid_offset, nm_i->free_nid_bitmap[nat_offset])) {
			ret = -EEXIST;
			goto rlse_nat_cache_lock;
		}

		add_free_nid(sbi, iindex, true, false);
		
		// check if a journal allocates the nid
		struct curseg_info * curseg = CURSEG_I(sbi, CURSEG_HOT_DATA);
		struct f2fs_journal * journal = curseg->journal;
		down_read(&(curseg->journal_rwsem));
		if (f2fs_lookup_journal_in_cursum(journal, NAT_JOURNAL, iindex, 0) >= 0) {
			ret = -EEXIST;
		}
		up_read(&(curseg->journal_rwsem));
	} else {
		// slow path: needs to read the nat entry from disk
		pg = get_current_nat_page(sbi, iindex);
		if (IS_ERR(pg)) {
			ret = PTR_ERR(pg);
			goto rlse_nat_cache_lock;
		}

		ret = scan_nat_page(sbi, pg, iindex);

		// get_current_nat_page -> ... -> __get_meta_page
		// holds the lock to scan_nat_page, when this is done,
		// the lock needs to be released
		f2fs_put_page(pg, 1);
		scan_curseg_cache(sbi);
	}

rlse_nat_cache_lock:
	f2fs_up_read(&(nm_i->nat_tree_lock));
	if (ret != 0) {
		mutex_unlock(&(nm_i->build_lock));
		goto out;
	}

	// update free nid and counter
	struct free_nid * i = __lookup_free_nid_list(nm_i, iindex);
	if (i == NULL) f2fs_bug_on(sbi, i == NULL);

	__move_free_nid(sbi, i, FREE_NID, PREALLOC_NID);
	nm_i->available_nids--;
	update_free_nid_bitmap(sbi, iindex, false, false);

	// unlock build lock
	mutex_unlock(&(nm_i->build_lock));                		
                                                      
	// nid claimed, create a VFS indoe structure      		
	struct inode * ino = new_inode(sb);               		
	struct f2fs_inode_info * fi = F2FS_I(ino);
	if (!ino) {                                       		
		ret = -ENOMEM;
		goto out;
	}

	// fill the metadata
	ino->i_ino = iindex;
	ino->i_mode = S_IFREG | 0644;
	ino->i_blocks = 0;
	simple_inode_init_ts(ino);
	set_nlink(ino, 0);
	ino->i_generation = get_random_u32();
	ino->i_state |= I_LINKABLE;
	fi->i_crtime = inode_get_mtime(ino);

	err = track_fn(sb, ino);
	BUG_ON(err < 0);

	if (insert_inode_locked(ino) < 0) {
		ret = -EINVAL;
		make_bad_inode(ino);
		goto rlse_ino;
	}

	fi->i_projid = make_kprojid(&init_user_ns, F2FS_DEF_PROJID);
	if ((err = f2fs_dquot_initialize(ino))) {
		ret = err;
		goto fail_drop;
	}

	if (test_opt(sbi, INLINE_XATTR))
		set_inode_flag(ino, FI_INLINE_XATTR);

	fi->i_inline_xattr_size = 0;
	if (f2fs_sb_has_extra_attr(sbi)) {
		set_inode_flag(ino, FI_EXTRA_ATTR);
		fi->i_extra_isize = F2FS_TOTAL_EXTRA_ATTR_SIZE;

		if (f2fs_has_inline_xattr(ino)) {
			if (f2fs_sb_has_flexible_inline_xattr(sbi)) {	
				fi->i_inline_xattr_size = F2FS_OPTION(sbi).inline_xattr_size;
			} else {
				fi->i_inline_xattr_size = DEFAULT_INLINE_XATTR_ADDRS;
			}
		}
	}	

	if (test_opt(sbi, INLINE_DATA) && f2fs_may_inline_data(ino))
		set_inode_flag(ino, FI_INLINE_DATA);

	// for debugfs: if CONFIG_F2FS_STAT_FS enabled
	stat_inc_inline_xattr(ino);
	stat_inc_inline_inode(ino);
	// stat_inc_inline_dir(ino); not needed for defragmenting regular files

	f2fs_set_inode_flags(ino);

	// init cache extent tree to optimizing reading block addresses
	f2fs_init_extent_tree(ino);

	// set inode file operations
	ino->i_op = &f2fs_file_inode_operations;
	ino->i_fop = &f2fs_file_operations;
	ino->i_mapping->a_ops = &f2fs_dblock_aops;

	// use f2fs journal and add inode to the orphan list
	f2fs_lock_op(sbi);
	if ((err = f2fs_acquire_orphan_inode(sbi))) {
		ret = err;
		f2fs_handle_failed_inode(ino); // this function does f2fs_unlock_op(sbi)
		goto out;
	}

	f2fs_down_write(&(fi->i_sem));
	pg = f2fs_new_inode_page(ino); // create a node page
	if (IS_ERR(pg)) {
		ret = PTR_ERR(pg);
		f2fs_up_write(&(fi->i_sem));
		f2fs_release_orphan_inode(sbi);
		f2fs_handle_failed_inode(ino);
		goto out;
	}
	
	clear_inode_flag(ino, FI_NEW_INODE);
	f2fs_update_time(sbi, REQ_TIME);
	f2fs_put_page(pg, 1); // release the page


	f2fs_add_orphan_inode(ino); // add orphan inode sync orphan to disk
	f2fs_alloc_nid_done(sbi, iindex);
	
	f2fs_up_write(&(fi->i_sem));
	f2fs_unlock_op(sbi);
	unlock_new_inode(ino);

	// ask GC to clean up for inode allocation
	f2fs_balance_fs(sbi, true);
	goto out;

fail_drop:
	dquot_drop(ino);
	ino->i_flags |= S_NOQUOTA;
	clear_nlink(ino);
	unlock_new_inode(ino);

rlse_ino:
	set_inode_flag(ino, FI_FREE_NID);
	iput(ino);

out:
	if (ret == EFSCORRUPTED) {
		f2fs_err(sbi, "NAT is corrupted");
		set_sbi_flag(sbi, SBI_NEED_FSCK);
		f2fs_handle_error(sbi, ERROR_INCONSISTENT_NAT);
	}

	return ret;
}

long f2fs_evfs_inode_alloc(struct super_block * sb, nid_t iindex)
{
	return __f2fs_evfs_inode_alloc(sb, iindex, f2fs_evfs_inode_track);
}

long f2fs_evfs_inode_alloc_gbl(struct super_block * sb)
{
	(void) sb;
	return 0;
} 

long f2fs_ioctl_evfs(unsigned int cmd, struct file * filp, unsigned long arg)
{
	struct inode * inode = file_inode(filp);
	struct super_block * sb = inode->i_sb;
	switch(cmd) {
		case F2FS_EVFS_HELLO:
			return f2fs_evfs_hello();
		case F2FS_EVFS_EXT_ALLOC:
		{
			evfs_iowr(struct f2fs_evfs_ext_alloc_args, arg, sb, f2fs_evfs_extent_alloc);
		}
		case F2FS_EVFS_INO_ALLOC:
		{
			return f2fs_evfs_inode_alloc(sb, (ino_t) arg);
		}
		default:
			return -ENOTTY;
	}
}

