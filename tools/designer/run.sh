#!/bin/bash
# usage: run.sh script.py [args]   (runs a designer script in headless Blender 4.0 with numpy/scipy on the path)
D="$(cd "$(dirname "$0")" && pwd)"
export PYTHONPATH="${AK_PY:-/home/claude/py312}:$D"
S="$1"; shift
exec nice -n 5 blender -b --factory-startup --python-use-system-env --python-exit-code 1 --python "$D/$S" -- "$@" 2>&1 | grep -v -E "^(Fra:|Blender |Saved:|Time:|$)|INFO: |Blender quit"
