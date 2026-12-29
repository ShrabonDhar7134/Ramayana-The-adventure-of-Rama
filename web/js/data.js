// Reads a model or motion file. The website serves assets/*.bin. The artifact copy (tools/pack.py) carries the same
// bytes as base64 text in assets/*.json, because its host serves JSON and not .bin.
const text = document.documentElement.dataset.models === 'json';
export async function bytes(url) {
  const r = await fetch(text ? url.replace(/\.bin$/, '.json') : url); if (!r.ok) throw new Error(url + ' ' + r.status);
  if (!text) return r.arrayBuffer();
  const b = (await r.json())[0].base64; if (Uint8Array.fromBase64) return Uint8Array.fromBase64(b).buffer;
  const s = atob(b), a = new Uint8Array(s.length); for (let i = 0; i < s.length; i++) a[i] = s.charCodeAt(i); return a.buffer;
}
