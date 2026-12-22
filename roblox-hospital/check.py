#!/usr/bin/env python3
"""Busca errores de diseno: caras coplanares superpuestas (parpadeo) y piezas duplicadas. Uso: check.py scene.json"""
import json, sys, collections
import numpy as np
P = json.load(open(sys.argv[1]))['parts']
EPS = .012
boxes = []
for i, p in enumerate(P):
    if p['shape'] == 'Ball' or p['tr'] >= 1 or p['head']: continue
    r = np.array(p['rot']).reshape(3, 3); h = np.array(p['size']) / 2
    if not np.allclose(np.abs(r).max(1), 1, atol=1e-5): continue      # solo piezas alineadas a los ejes
    e = np.abs(r) @ h; c = np.array(p['pos'])
    if p['shape'] == 'Block': faces = [(a, sg) for a in range(3) for sg in (-1, 1)]
    elif p['shape'] == 'Wedge':
        faces = []
        for v in ((0, -1, 0), (0, 0, 1)):
            w = r @ np.array(v); a = int(np.argmax(np.abs(w))); faces.append((a, int(np.sign(w[a]))))
    else:
        a = int(np.argmax(np.abs(r[:, 0]))); faces = [(a, -1), (a, 1)]; o = [k for k in range(3) if k != a]; e = e.copy(); e[o] *= .7
    boxes.append((i, c - e, c + e, faces))
lo = np.array([b[1] for b in boxes]); hi = np.array([b[2] for b in boxes]); idx = np.array([b[0] for b in boxes])
solid = np.array([P[i]['shape'] == 'Block' and P[i]['tr'] == 0 for i in idx])
F = collections.defaultdict(list)
for k, b in enumerate(boxes):
    for a, sg in b[3]:
        F[(a, sg)].append((b[2][a] if sg > 0 else b[1][a], k))
bad = []
for (a, sg), L in F.items():
    L.sort(); v = np.array([x[0] for x in L]); ks = np.array([x[1] for x in L]); o = [k for k in range(3) if k != a]
    for n in range(len(L)):
        m = np.searchsorted(v, v[n] + EPS)
        if m <= n + 1: continue
        k = ks[n]; J = ks[n + 1:m]
        l = np.maximum(lo[J][:, o], lo[k][o]); h = np.minimum(hi[J][:, o], hi[k][o]); d = h - l; ok = (d > .03).all(1)
        for j, l2, h2 in zip(J[ok], l[ok], h[ok]):
            A, B = P[idx[k]], P[idx[j]]
            # visible? muestreo de puntos justo fuera de la cara
            q = np.zeros((9, 3)); g = [(x, y) for x in (.1, .5, .9) for y in (.1, .5, .9)]
            for t, (x, y) in enumerate(g): q[t, o[0]] = l2[0] + (h2[0] - l2[0]) * x; q[t, o[1]] = l2[1] + (h2[1] - l2[1]) * y; q[t, a] = v[n] + sg * (EPS + .012)
            cov = np.array([((lo[solid] < z) & (hi[solid] > z)).all(1).any() for z in q])
            if cov.all() or (sg < 0 and a == 1 and v[n] < .3): continue
            same = A['color'] == B['color'] and A['mat'] == B['mat'] and A['mat'] in ('SmoothPlastic', 'Neon', 'Glass')
            bad.append((round(float(np.prod(h2 - l2)), 2), same, '/'.join(x[0] for x in A['path'][-2:]) + ':' + A['name'], '/'.join(x[0] for x in B['path'][-2:]) + ':' + B['name'], 'xyz'[a], round(float(v[n]), 3), [round(float(x), 1) for x in (l2 + h2) / 2]))
dup = [k for k, c in collections.Counter((tuple(p['pos']), tuple(p['size']), tuple(p['rot'])) for p in P).items() if c > 1]
vis = [b for b in bad if not b[1] and b[0] > .03]
print('piezas revisadas:', len(boxes), '| duplicadas:', len(dup), '| parpadeo visible:', len(vis), '| mismo color liso (invisible):', len(bad) - len(vis))
seen = collections.Counter()
for b in sorted(vis, reverse=True):
    seen[b[2:5]] += 1
    if seen[b[2:5]] == 1: print(b)
