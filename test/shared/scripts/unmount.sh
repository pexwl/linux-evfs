#!/bin/bash
set -eu
(( $EUID == 0 ))
umount -d "$TEVFS_MNT_PT"

