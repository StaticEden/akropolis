#!/bin/bash
# mirror.sh look.tscn args : armourer private mirror, a copy of lk with its own folder and lock
V=/home/claude/view_armourer; A=/home/claude/akropolis; mkdir -p $V/assets/models $V/assets/textures/pbr $V/shots; cd $V
for d in shaders scripts tests tools; do ln -sfn $A/$d $d; done; cp -u $A/project.godot .; sed -i '/run\/main_scene/d' project.godot
for d in characters gear weapons cosmetics; do ln -sfn $A/assets/models/$d assets/models/$d; done; for d in skin hair env; do ln -sfn $A/assets/textures/$d assets/textures/$d; done
for f in $A/assets/textures/pbr/*_{col,nrm,orm}.jpg; do case $f in */world_*) ;; *) ln -sf $f assets/textures/pbr/;; esac; done; ln -sfn $A/shots/armourer shots/armourer
G=/home/claude/godotengine/godot/bin/godot.linuxbsd.editor.x86_64
exec 9>/tmp/lk_armourer.lock; flock 9
[ "$1" = import ] && { timeout 500 $G --headless --path $V --import 2>&1 9>&- | grep -E "Parse Error|SHADER ERROR|SCRIPT ERROR" -A1 | grep -v "preload\|Could not" | head -${N:-8}; shift; }
[ -z "$1" ] && exit
L=$(mktemp); S=$(date +%s)
setsid timeout ${T:-300} xvfb-run -a -s "-screen 0 1920x1080x24" $G --path $V --audio-driver Dummy --rendering-driver vulkan --resolution ${R:-960x540} "$@" > $L 2>&1 9>&- &
P=$!; disown
while kill -0 $P 2>/dev/null; do grep -q "^SHOT" $L && { sleep .3; break; }; sleep .5; done
kill -9 -- -$P 2>/dev/null; grep -E "SHOT|SHADER|SCRIPT ERROR|Parse|ERROR" $L | sort | uniq -c | head -8; echo "$(( $(date +%s) - S )) s"; rm -f $L
