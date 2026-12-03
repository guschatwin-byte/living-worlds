#!/bin/sh
# page.sh N [dpi]  -> renders PDF page N for viewing (no text is copied out)
N=$1; DPI=${2:-130}
pdftoppm -r $DPI -gray -f $N -l $N -png /mnt/user-data/uploads/Dir_LND_1927_V1.pdf /home/claude/cache/dir1927/v$DPI
