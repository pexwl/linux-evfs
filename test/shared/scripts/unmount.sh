#!/bin/bash
set -eu
(( $EUID == 0 ))
umount "$TEVFS_MNT_PT"

