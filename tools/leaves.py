import sys, os, numpy as np
from PIL import Image
from scipy import ndimage as nd
a = np.asarray(Image.open(sys.argv[1]).convert('RGBA')).astype(float); al = a[..., 3:] / 255; H, W = al.shape[:2]
q = lambda x: x.reshape(H // 2, 2, W // 2, 2, -1).mean((1, 3)); A = q(al); C = q(a[..., :3] * al) / np.maximum(A, 1e-3); C[A[..., 0] < .02] = (38, 60, 24)
out = np.zeros((H // 2, W // 2, 4), 'u1')
for j in range(2):  # colour bleeds outward so distant leaves keep clean edges
    for i in range(4):
        s = np.s_[j * 512:(j + 1) * 512, i * 512:(i + 1) * 512]; m = A[s][..., 0] > .4; k = nd.distance_transform_edt(~m, return_distances=False, return_indices=True); c = C[s][k[0], k[1]]; out[s] = np.dstack([np.clip(c, 0, 255), A[s] * 255]).astype('u1'); print(j * 4 + i, 'cover', m.mean().round(2), 'mean', c[m[k[0], k[1]]].mean(0).round())
Image.fromarray(out).save(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../web/assets/leaves.webp'), quality=84, alpha_quality=92, method=6); b = Image.new('RGB', (W // 2, H // 2), (120, 130, 140)); im = Image.fromarray(out); b.paste(im, (0, 0), im); b.save('/tmp/leaves.png')
