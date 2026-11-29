#include <linux/list.h>
#include <linux/fs.h>
#include <linux/hash.h>
#include <linux/uaccess.h>
#include <linux/slab.h>

#ifndef GENERIC_EVFS
#define GENERIC_EVFS

#define TINO_HTBL_BITS 10

#define evfs_iow(type, arg, obj, callee) do {									\
		type k_args;															\
		type __user * u_args = (type __user *) arg;								\
		if (copy_from_user(&(k_args.in), &(u_args->in), sizeof(k_args.in)))		\
			return -EFAULT;														\
																				\
		return callee(obj, &k_args);											\
	} while (0)


#define evfs_ior(type, arg, obj, callee) do {									\
		type k_args;															\
		type __user * u_args = (type __user *) arg;								\
		long ret = callee(obj, &k_args);										\
		if (copy_to_user(&(u_args->out), &(k_args.out), sizeof(k_args.out)))	\
			return -EFAULT;														\
																				\
		return ret;																\
	} while (0)


#define evfs_iowr(type, arg, obj, callee) do {									\
		type k_args;															\
		type __user * u_args = (type __user *) arg;								\
		if (copy_from_user(&(k_args.in), &(u_args->in), sizeof(k_args.in)))		\
			return -EFAULT;														\
																				\
		long ret = callee(obj, &k_args);										\
		if (copy_to_user(&(u_args->out), &(k_args.out), sizeof(k_args.out)))	\
			return -EFAULT;														\
																				\
		return ret;																\
	} while (0)


#define evfs_arr_iowr(type, arg, mem_arr_ent_type, mem_arr, mem_len,			\
			mem_max_len, obj, callee) do {										\
		type k_args;															\
		type __user * u_args = (type __user *) arg;								\
		void __user * u_arr;													\
		if (copy_from_user(&(k_args.in), &(u_args->in), sizeof(k_args.in)))		\
			return -EFAULT;														\
																				\
		if (copy_from_user(&u_arr, &(u_args->out.mem_arr), sizeof(void *)))		\
			return -EFAULT;														\
																				\
		size_t arr_size = sizeof(mem_arr_ent_type) * k_args.in.mem_max_len;		\
		k_args.out.mem_arr = (mem_arr_ent_type *) kmalloc(arr_size,				\
			GFP_KERNEL);														\
																				\
		if (k_args.out.mem_arr == NULL) return -ENOMEM;							\
																				\
		long ret = callee(obj, &k_args);										\
		if (copy_to_user(&(u_args->out.mem_len), &(k_args.out.mem_len),			\
			 sizeof(k_args.out.mem_len))) {										\
			kfree(k_args.out.mem_arr);											\
			return -EFAULT;														\
		}																		\
																				\
		if (copy_to_user(u_arr, k_args.out.mem_arr, arr_size)) {				\
			kfree(k_args.out.mem_arr);											\
			return -EFAULT;														\
		}																		\
																				\
		kfree(k_args.out.mem_arr);												\
		return ret;																\
	} while (0)


typedef long (* evfs_inode_alloc_gbl)(struct super_block *);
typedef long (* evfs_track_fn)(struct super_block *, struct inode *);

struct evfs_ext
{
	unsigned long long lblk;
	unsigned long long pblk;
	unsigned long long len;	
};

struct evfs_ht_bucket
{
	spinlock_t lock;
	struct hlist_head head;
};

struct evfs_tblk_tracker
{
	struct inode * global_inode;
};

struct evfs_tino_tracker
{
	struct evfs_ht_bucket tbl[1 << TINO_HTBL_BITS];
};

long evfs_tblk_tracker_init(struct super_block *, evfs_inode_alloc_gbl, struct evfs_tblk_tracker *);
void evfs_tblk_tracker_final(struct evfs_tblk_tracker *);
void evfs_tino_tracker_init(struct evfs_tino_tracker *);
void evfs_tino_tracker_final(struct evfs_tino_tracker *);
int evfs_tino_hold(struct evfs_tino_tracker *, struct inode *);
int evfs_tino_release(struct evfs_tino_tracker *, unsigned long);

#endif

