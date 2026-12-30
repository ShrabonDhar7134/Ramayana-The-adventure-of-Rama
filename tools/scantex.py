"""Turns free scanned textures (Poly Haven, CC0) into the game's ground, bark, rock and fern maps. SRC holds x/ and m/ downloads."""
import sys, os, numpy as np
from PIL import Image
S = sys.argv[1]; O = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../web/assets/')
L = lambda p, n=1024, m='RGB': np.asarray(Image.open(p).convert(m).resize((n, n), Image.LANCZOS)).astype(float)
def save(a, n, q): Image.fromarray(np.clip(a, 0, 255).astype('u1')).save(O + n, quality=q, subsampling=0 if '_n' in n else 2)
def tone(a, mean, sat=1, con=1):
    g = a.mean(2, keepdims=True); a = g + (a - g) * sat; m = a.mean((0, 1)); a = (a - m) * con + m; return a * (np.array(mean) / a.mean((0, 1)))
def nrm(k, n=1024):  # red, green: normal (green flipped for the land shader); blue: height
    a = L(f'{S}/x/{k}_nor_gl.jpg', n); h = L(f'{S}/x/{k}_Displacement.jpg', n, 'L') if os.path.exists(f'{S}/x/{k}_Displacement.jpg') else L(f'{S}/x/{k}_Diffuse.jpg', n, 'L')
    lo, hi = np.percentile(h, [2, 98]); return np.dstack([a[..., 0], 255 - a[..., 1], np.clip((h - lo) / (hi - lo + 1e-6) * 255, 0, 255)])
for out, k, mean, sat, con in [('litter', 'forest_leaves_03', (84, 73, 48), 1.15, 1.15), ('grass', 'forest_leaves_02', (92, 98, 42), 1.1, 1.0), ('path', 'forest_ground_06', (142, 106, 74), 1.0, 1.5)]:
    c = L(f'{S}/x/{k}_Diffuse.jpg'); ao = f'{S}/x/{k}_AO.jpg'; c = tone(c, mean, sat, con)
    if os.path.exists(ao): c *= (.35 + .65 * L(ao, 1024, 'L') / 255)[..., None]
    save(c, f'g_{out}_c.jpg', 80); save(nrm(k), f'g_{out}_n.jpg', 84)
c = L(f'{S}/x/bark_brown_02_Diffuse.jpg'); ao = L(f'{S}/x/bark_brown_02_AO.jpg', 1024, 'L') / 255 if os.path.exists(f'{S}/x/bark_brown_02_AO.jpg') else 1
save(tone(c, (112, 92, 68), .95, 1.05) * (.4 + .6 * np.atleast_3d(ao)), 'bark_c.jpg', 82); save(L(f'{S}/x/bark_brown_02_nor_gl.jpg'), 'bark_n.jpg', 86)
for i in (1, 2):
    d = f'{S}/m/rock_moss_set_0{i}/textures/rock_moss_set_0{i}_'; c = L(d + 'diff_1k.jpg'); save(tone(c, (104, 102, 84) if i == 1 else (100, 102, 88), .85, 1.1), f'rock{i}_c.jpg', 80); save(L(d + 'nor_gl_1k.jpg'), f'rock{i}_n.jpg', 82)
import glob
f = glob.glob(f'{S}/m/fern_02/textures/*'); print([os.path.basename(x) for x in f])
d = [x for x in f if 'diff' in x or 'col' in x][0]; al = [x for x in f if 'alpha' in x]; im = Image.open(d).convert('RGBA'); a = np.asarray(im).astype(float)
if al: a = np.dstack([a[..., :3], np.asarray(Image.open(al[0]).convert('L').resize(im.size))])
Image.fromarray(a.astype('u1')).resize((1024, 1024), Image.LANCZOS).save(O + 'fern_c.webp', quality=82, alpha_quality=92, method=6)
