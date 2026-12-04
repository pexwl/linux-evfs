#!/bin/bash

set -eu
if [ ! -d "$TEVFS_MNT_PT" ]; then
    mkdir -p "$TEVFS_MNT_PT"
fi

