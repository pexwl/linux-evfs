# an estimate minimum of `ovp_ratio` is `r` such that
# (2 * (100 / r + 1) + 6) * s <= M - 2
# but there other factors too.
#
# for more information see
# - https://github.com/Sys-AI-Foundation/f2fs-tools/blob/b75fd00851970225c16e13dd4807ed035bd780ab/fsck/resize.c#L118
# - https://sourceforge.net/p/linux-f2fs/mailman/linux-f2fs-devel/thread/20170223192719.GD2026@jaegeuk.local/
#

_ENVS_ = {
    "img_path": "/tmp/img.f2fs",
    "mnt_pt": "/tmp/d.f2fs",
    "img_size": "64M",
    "ovp_ratio": "20"
}

