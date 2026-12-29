#!/bin/bash
# parse every module as a module (plain `node --check` on .js can miss errors)
cd "$(dirname "$0")/../web/js"; for f in *.js; do node --input-type=module --check < $f > /tmp/chk 2>&1 || { echo "BAD $f"; head -5 /tmp/chk | cut -c1-300; }; done; echo checked
