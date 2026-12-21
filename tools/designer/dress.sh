#!/bin/bash
# dress.sh out.png set race "anims" cams cols WxH weapon@bone [extra]  : posed contact sheet of a dressed character
D="$(cd "$(dirname "$0")" && pwd)"; o=$1; s=$2; r=$3; a=$4; c=$5; n=$6; w=$7; k=$8; shift 8
$D/run.sh sheet.py $o $w $n $c characters/race_$r.glb gear/${s}_{head,body,hands,legs,feet}.glb --hide Torso,Arms,Hands,Legs,Feet,Hair_1,Hair_2,Hair_3,Hair_4 --a "$a" ${k:+--weapon $k} "$@" | grep -iE "error|Trace"
