#!/bin/bash
# look.sh tag char : close-ups and full figure on one sheet -> /tmp/r.png
cd "$(dirname "$0")"; bash heads.sh $1 $2 & bash full.sh $1 $2; wait; python3 -c "
from PIL import Image
a=Image.open('/tmp/fb/$1_$2.png');b=Image.open('/tmp/fb/$1_$2_full.png');w=Image.new('RGB',(1860,1760));w.paste(a,(0,0));w.paste(b,(0,760));w.save('/tmp/${3:-r}.png')"
