#!/bin/bash
# heads.sh tag [chars...] : front, three-quarter and hand close-ups of each character -> /tmp/fb/<tag>_<char>.png
cd "$(dirname "$0")"; t=$1; shift; mkdir -p /tmp/fb
for c in "$@"; do ( D=/tmp/fb/$t.$c; mkdir -p $D; q="viewer.html?c=$c&pose=${P:-idle}&t=${T:-1}&face=${F:-}&fov=26"
timeout 110 node shot.mjs $D/0.png "$q&head=.95,.25" 620 760 -- $D/1.png "$q&head=.95,-.9" 620 760 -- $D/2.png "$q&head=.75,.4,.2&bone=handL" 620 760 2>&1 | grep -v 404
python3 - $D /tmp/fb/${t}_$c.png <<'P'
import sys;from PIL import Image
I=[Image.open(f'{sys.argv[1]}/{i}.png').convert('RGB') for i in range(3)];w=Image.new('RGB',(1860,760))
for i,x in enumerate(I):w.paste(x,(i*620,0))
w.save(sys.argv[2])
P
) & done; wait
