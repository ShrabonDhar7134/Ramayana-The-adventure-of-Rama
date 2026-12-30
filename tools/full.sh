#!/bin/bash
# full.sh tag chars... : front, back and side of the whole figure -> /tmp/fb/<tag>_<char>_full.png
cd "$(dirname "$0")"; t=$1; shift; mkdir -p /tmp/fb
for c in "$@"; do ( D=/tmp/fb/$t.$c.f; mkdir -p $D; q="viewer.html?c=$c&pose=${P:-idle}&t=${T:-1}&fov=26&cam=0,1.15,${Z:-4.6}&at=0,${Y:-.98},0"
timeout 110 node shot.mjs $D/0.png "$q&ry=0" 620 1000 -- $D/1.png "$q&ry=2.6" 620 1000 -- $D/2.png "$q&ry=-1.1" 620 1000 2>&1 | grep -v 404
python3 - $D /tmp/fb/${t}_${c}_full.png <<'P'
import sys;from PIL import Image
I=[Image.open(f'{sys.argv[1]}/{i}.png').convert('RGB') for i in range(3)];w=Image.new('RGB',(1860,1000))
for i,x in enumerate(I):w.paste(x,(i*620,0))
w.save(sys.argv[2])
P
) & done; wait
