#!/bin/sh
# crop.sh PAGE COL Y0 Y1 [COLS]  -> zoomed view (250 dpi) of column COL (1-5), from fraction Y0 to Y1 of the page height
# COLS (default 1) widens the crop to that many columns. Views the page; copies no text.
P=$1; C=$2; Y0=$3; Y1=$4; N=${5:-1}; DPI=250
W=$(python3 -c "print(int(601.2/72*$DPI))"); H=$(python3 -c "print(int(842.64/72*$DPI))")
X=$(python3 -c "print(int($W*(0.045+0.184*($C-1))))"); CW=$(python3 -c "print(int($W*0.196*$N))")
Y=$(python3 -c "print(int($H*$Y0))"); CH=$(python3 -c "print(int($H*($Y1-$Y0)))")
pdftoppm -r $DPI -gray -f $P -l $P -x $X -y $Y -W $CW -H $CH -png /mnt/user-data/uploads/Dir_LND_1927_V1.pdf /home/claude/cache/dir1927/z_${P}_${C}_$(echo $Y0 | tr -d .)
ls /home/claude/cache/dir1927/z_${P}_${C}_$(echo $Y0 | tr -d .)*.png
