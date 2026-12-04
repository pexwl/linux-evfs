#!/bin/bash

set -eu
(( $EUID == 0 ))
blockdev --flushbufs "$TARGET"

