#!/bin/bash

set -eu
(( $EUID == 0 ))
chown "$TEVFS_USER":"$TEVFS_GROUP" "$TARGET"

