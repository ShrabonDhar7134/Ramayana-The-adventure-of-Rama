#!/bin/bash
# six heads on one sheet -> /tmp/fb/o.png
cd "$(dirname "$0")"; P=idle ./heads.sh c ravana mendicant maricha & P=idle ./heads.sh c surpa akampana; wait; P=sitaWalk ./heads.sh c sita
python3 -c "
from PIL import Image
W=Image.new('RGB',(1860,1520))
for i,n in enumerate(['ravana','mendicant','maricha','surpa','akampana','sita']):
  im=Image.open(f'/tmp/fb/c_{n}.png').crop((0,0,620,760));W.paste(im,(i%3*620,i//3*760))
W.save('/tmp/fb/o.png')"
