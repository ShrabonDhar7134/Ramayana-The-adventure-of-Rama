#!/bin/bash
# runs.sh step max scenes... : plays scenes side by side (two at a time)
cd "$(dirname "$0")"; st=$1; mx=$2; shift 2
for s in "$@"; do (WALL=${WALL:-85} timeout 112 node play.mjs $s $st $mx > /tmp/l$s 2>&1; python3 contact.py $s 0 ${N:-18}) & while [ $(jobs -r | wc -l) -ge ${J:-3} ]; do sleep 1; done; done; wait; for s in "$@"; do cat /tmp/l$s; done
