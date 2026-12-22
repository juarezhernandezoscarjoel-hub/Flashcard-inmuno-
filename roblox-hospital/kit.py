"""Piezas basicas para construir modelos de Roblox desde Python y exportarlos a XML."""
import math
from xml.sax.saxutils import escape
import numpy as np

MAT = dict(SmoothPlastic=272, Neon=288, Wood=512, Concrete=816, Brick=848, Metal=1088, Grass=1280,
           Fabric=1312, Asphalt=1376, Pavement=836, Glass=1568, Plaster=2310, Rubber=2311)


def rot(x=0, y=0, z=0):
    x, y, z = (math.radians(a) for a in (x, y, z))
    cx, sx, cy, sy, cz, sz = math.cos(x), math.sin(x), math.cos(y), math.sin(y), math.cos(z), math.sin(z)
    rx = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
    ry = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
    rz = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
    return ry @ rx @ rz


class Frame:
    """Sistema de coordenadas local (equivale a un CFrame)."""

    def __init__(self, pos=(0, 0, 0), r=None):
        self.p = np.array(pos, float)
        self.r = np.eye(3) if r is None else np.array(r, float)

    def __mul__(self, o):
        return Frame(self.p + self.r @ o.p, self.r @ o.r)


class Scene:
    def __init__(self):
        self.parts = []
        self.path = ()
        self.uid = 0

    class _Group:
        def __init__(self, s, name):
            self.s, self.name = s, name

        def __enter__(self):
            self.old = self.s.path
            self.s.uid += 1
            self.s.path = self.old + ((self.name, self.s.uid),)

        def __exit__(self, *a):
            self.s.path = self.old

    def group(self, name):
        return Scene._Group(self, name)

    def add(self, size, frame, color, mat='SmoothPlastic', shape='Block', name='Part', tr=0., refl=0.,
            collide=True, shadow=True, extra=None):
        size = [float(a) for a in size]
        assert min(size) >= .05 - 1e-9, (self.path, name, size)
        p = dict(size=size, pos=frame.p.copy(), rot=frame.r.copy(), color=tuple(int(c) for c in color), mat=mat,
                 shape=shape, name=name, tr=tr, refl=refl, collide=collide, shadow=shadow, extra=extra, path=self.path)
        self.parts.append(p)
        return p

    def box(self, x0, x1, y0, y1, z0, z1, color, mat='SmoothPlastic', f=None, **k):
        x0, x1 = min(x0, x1), max(x0, x1)
        z0, z1 = min(z0, z1), max(z0, z1)
        c = Frame(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
        return self.add((x1 - x0, y1 - y0, z1 - z0), f * c if f else c, color, mat, **k)

    def beam(self, a, b, w, h, color, mat='SmoothPlastic', f=None, **k):
        """Viga de a hasta b (eje largo = Z local)."""
        a, b = np.array(a, float), np.array(b, float)
        d = b - a
        n = np.linalg.norm(d)
        z = d / n
        up = np.array([0, 1., 0]) if abs(z[1]) < .98 else np.array([1., 0, 0])
        x = np.cross(up, z)
        x /= np.linalg.norm(x)
        c = Frame((a + b) / 2, np.stack([x, np.cross(z, x), z], 1))
        return self.add((w, h, n), f * c if f else c, color, mat, **k)

    def wedge(self, x0, x1, y0, y1, z0, z1, high, color, mat='SmoothPlastic', f=None, **k):
        """Cuna con la parte alta hacia 'high' (+x, -x, +z, -z)."""
        yaw = {'+z': 0, '-z': 180, '+x': 90, '-x': -90}[high]
        x0, x1, z0, z1 = min(x0, x1), max(x0, x1), min(z0, z1), max(z0, z1)
        dx, dz = x1 - x0, z1 - z0
        c = Frame(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), rot(y=yaw))
        size = (dx, y1 - y0, dz) if high[1] == 'z' else (dz, y1 - y0, dx)
        return self.add(size, f * c if f else c, color, mat, 'Wedge', **k)

    def cyl(self, center, r, length, axis, color, mat='SmoothPlastic', f=None, **k):
        rr = {'x': np.eye(3), 'y': rot(z=90), 'z': rot(y=90)}[axis]
        c = Frame(center, rr)
        return self.add((length, 2 * r, 2 * r), f * c if f else c, color, mat, 'Cylinder', **k)

    def ball(self, center, r, color, mat='SmoothPlastic', f=None, **k):
        c = Frame(center)
        return self.add((2 * r,) * 3, f * c if f else c, color, mat, 'Ball', **k)

    def tri(self, a, b, c, normal, depth, color, mat='SmoothPlastic', **k):
        """Prisma triangular: a,b,c son la cara exterior; se extiende 'depth' en contra de normal."""
        P = [np.array(q, float) for q in (a, b, c)]
        n = np.array(normal, float)
        L = [np.linalg.norm(P[(i + 1) % 3] - P[i]) for i in range(3)]
        i = int(np.argmax(L))
        A, B, C = P[i], P[(i + 1) % 3], P[(i + 2) % 3]
        e = (B - A) / L[i]
        t = (C - A) @ e
        F = A + e * t
        h = np.linalg.norm(C - F)
        for Q, l in ((A, t), (B, L[i] - t)):
            if l < .05 or h < .05:
                continue
            z = (F - Q) / l
            y = (C - F) / h
            x = np.cross(y, z)
            self.add((depth, h, l), Frame((Q + C) / 2 - n * depth / 2, np.stack([x, y, z], 1)), color, mat, 'Wedge', **k)


# ------------------------------------------------------------------ exportar
def _props(p):
    r = p['rot']
    cf = ''.join(f'<{k}>{v:.6g}</{k}>' for k, v in zip(
        ['X', 'Y', 'Z', 'R00', 'R01', 'R02', 'R10', 'R11', 'R12', 'R20', 'R21', 'R22'],
        [round(a, 4) for a in p['pos']] + [round(a, 7) + 0. for a in r.ravel()]))
    c = p['color']
    s = p['size']
    b = lambda v: 'true' if v else 'false'
    o = (f'<string name="Name">{escape(p["name"])}</string><bool name="Anchored">true</bool>'
         f'<bool name="CanCollide">{b(p["collide"])}</bool><bool name="CastShadow">{b(p["shadow"])}</bool>'
         f'<CoordinateFrame name="CFrame">{cf}</CoordinateFrame>'
         f'<Color3uint8 name="Color3uint8">{0xFF000000 | c[0] << 16 | c[1] << 8 | c[2]}</Color3uint8>'
         f'<token name="Material">{MAT[p["mat"]]}</token>'
         f'<Vector3 name="size"><X>{s[0]:.6g}</X><Y>{s[1]:.6g}</Y><Z>{s[2]:.6g}</Z></Vector3>'
         '<token name="TopSurface">0</token><token name="BottomSurface">0</token>')
    if p['tr']:
        o += f'<float name="Transparency">{p["tr"]}</float>'
    if p['refl']:
        o += f'<float name="Reflectance">{p["refl"]}</float>'
    if p['shape'] in ('Cylinder', 'Ball'):
        o += f'<token name="shape">{dict(Ball=0, Cylinder=2)[p["shape"]]}</token>'
    return o


class Writer:
    def __init__(self):
        self.n = 0
        self.o = ['<roblox version="4">']

    def item(self, cls, props, inner=None, ref=None):
        self.n += 1
        self.o.append(f'<Item class="{cls}" referent="{ref or "R%d" % self.n}"><Properties>{props}</Properties>')
        if inner:
            inner()
        self.o.append('</Item>')

    def part(self, p):
        e = p['extra'] or {}

        def inner():
            if 'head' in e:
                self.item('SpecialMesh', '<string name="Name">Mesh</string><token name="MeshType">0</token>'
                          '<Vector3 name="Scale"><X>1.25</X><Y>1.25</Y><Z>1.25</Z></Vector3>')
                self.item('Decal', '<string name="Name">face</string><token name="Face">5</token>'
                          '<Content name="Texture"><url>rbxasset://textures/face.png</url></Content>')
            if 'light' in e:
                rng, br = e['light']
                self.item('PointLight', f'<string name="Name">Luz</string><float name="Range">{rng}</float>'
                          f'<float name="Brightness">{br}</float>')
        cls = {'Wedge': 'WedgePart'}.get(p['shape'], 'SpawnLocation' if 'spawn' in e else 'Part')
        pr = _props(p)
        if 'spawn' in e:
            pr += '<bool name="Neutral">true</bool><int name="Duration">0</int>'
        self.item(cls, pr, inner if e else None)

    def tree(self, parts, depth=0):
        """Convierte la ruta de cada pieza en Modelos anidados."""
        groups = {}
        for p in parts:
            if len(p['path']) > depth:
                groups.setdefault(p['path'][depth], []).append(p)
            else:
                self.part(p)
        for (name, _), ps in groups.items():
            self.item('Model', f'<string name="Name">{escape(name)}</string>', lambda ps=ps: self.tree(ps, depth + 1))

    def save(self, fn):
        open(fn, 'w').write('\n'.join(self.o + ['</roblox>']))
