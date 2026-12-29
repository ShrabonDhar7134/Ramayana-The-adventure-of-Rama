#!/bin/bash
# rebuild every human character, four at a time
cd "$(dirname "$0")"; P=/home/user/bvenv/bin/python; for w in "men.py rama" "sita.py" "men.py lakshmana" "others.py ravana" "others.py mendicant" "others.py maricha" "others.py surpa" "others.py akampana"; do $P $w 2>&1 | tail -3 & [ $(jobs -r | wc -l) -ge 4 ] && wait -n; done; wait
