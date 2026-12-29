#!/bin/bash
# sheet.sh out  w h  url url ...   -> montage
out=$1;w=$2;h=$3;shift 3;a=();i=0;f=()
for u in "$@";do [ $i -gt 0 ]&&a+=(--);a+=(/tmp/_$i.png "$u" $w $h);f+=(/tmp/_$i.png);i=$((i+1));done
timeout 110 node $(dirname $0)/shot.mjs "${a[@]}" 2>&1|grep -v 404
python3 - $out ${f[@]} <<'P'
import sys;from PIL import Image
I=[Image.open(f).convert('RGB') for f in sys.argv[2:]];w=Image.new('RGB',(sum(i.width for i in I),I[0].height));x=0
for i in I:w.paste(i,(x,0));x+=i.width
w.save(sys.argv[1])
P
