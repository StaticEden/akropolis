#!/bin/bash
# look.sh out.png set race cams WxH [extra preview args]  : dressed character
D="$(cd "$(dirname "$0")" && pwd)"; o=$1; s=$2; r=$3; c=$4; w=$5; shift 5
$D/run.sh preview.py $o $w $c characters/race_$r.glb gear/${s}_{head,body,hands,legs,feet}.glb --hide Torso,Arms,Hands,Legs,Feet,Hair_1,Hair_2,Hair_3,Hair_4 "$@" | grep -iE "error|Trace"
