"""Builds the copy of web/ that is published as an artifact: python3 pack.py OUT. Models become JSON text; dev pages are left out."""
import sys, os, shutil, base64, json, glob
web = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'web'); out = sys.argv[1]
if os.path.exists(out): sys.exit(out + ' exists already')
shutil.copytree(web, out, ignore=shutil.ignore_patterns('test.html', 'viewer.html'))
for f in glob.glob(out + '/assets/*.bin'):
    b = open(f, 'rb').read(); n = os.path.basename(f)
    json.dump([{'what': 'mesh or motion data for ' + n[:-4] + ', base64 of ' + n, 'base64': base64.b64encode(b).decode()}], open(f[:-4] + '.json', 'w')); os.remove(f)
p = out + '/index.html'; s = open(p).read(); assert '<html' in s
open(p, 'w').write(s.replace('<html', '<html data-models="json"', 1))
