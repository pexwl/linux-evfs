#!/bin/bash

set -eu
(( $EUID == 0 ))
losetup -d "$TEVFS_LOOP_DEV"

