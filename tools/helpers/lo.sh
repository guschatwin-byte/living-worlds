#!/bin/sh
# lo.sh PAGE...: render pages at 95 dpi (grey) into the cache if not there yet
cd /home/claude/cache/dir1927
for n in "$@"; do f=$(printf "lo-%04d.png" $n); [ -f $f ] || pdftoppm -r 95 -gray -f $n -l $n -png /mnt/user-data/uploads/Dir_LND_1927_V1.pdf lo; done
