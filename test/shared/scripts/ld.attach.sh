#!/bin/bash

set -eu
(( $EUID == 0 ))
losetup "$TEVFS_LOOP_DEV" "$TEVFS_IMG_PATH"

