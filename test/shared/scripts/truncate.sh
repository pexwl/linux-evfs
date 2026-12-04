#!/bin/bash

set -eu
truncate -s "$TEVFS_DISK_SIZE" "$TEVFS_IMG_PATH"

