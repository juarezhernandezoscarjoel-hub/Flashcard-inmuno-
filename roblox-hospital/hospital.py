"""Edificio del hospital: exterior, azotea, vestibulos, marquesina y letrero."""
import numpy as np
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
import mapbox_earcut
from kit import Frame, rot

CREAM = (229, 225, 211); DARK = (61, 56, 63); DARK2 = (47, 45, 52); PANE = (62, 71, 90); GLASS = (150, 172, 192)
ROOF = (158, 158, 168); CONC = (163, 164, 174); METAL = (176, 180, 188); WHITE = (240, 241, 244); LIGHT = (205, 208, 214)


def fb(s, face, plane, a0, a1, y0, y1, d0, d1, color, mat='SmoothPlastic', **k):
    """Caja pegada a una fachada: a = coordenada lateral del mundo, d = distancia hacia afuera."""
    sg = 1 if face[0] == '+' else -1
    p = sorted((plane + sg * d0, plane + sg * d1))
    if face[1] == 'z':
        return s.box(a0, a1, y0, y1, p[0], p[1], color, mat, **k)
    return s.box(p[0], p[1], y0, y1, a0, a1, color, mat, **k)


def wall(s, face, plane, a0, a1, y0, y1, holes, color=CREAM, mat='Plaster', t=1.):
    """Muro con huecos reales. Los huecos de una misma fila comparten altura."""
    rows = {}
    for h in holes:
        rows.setdefault((h[2], h[3]), []).append(h)
    y = y0
    for (h0, h1), hs in sorted(rows.items()):
        if h0 - y > .05:
            fb(s, face, plane, a0, a1, y, h0, -t, 0, color, mat, name='Muro')
        a = a0
        for h in sorted(hs):
            if h[0] - a > .05:
                fb(s, face, plane, a, h[0], h0, h1, -t, 0, color, mat, name='Muro')
            a = h[1]
        if a1 - a > .05:
            fb(s, face, plane, a, a1, h0, h1, -t, 0, color, mat, name='Muro')
        y = h1
    if y1 - y > .05:
        fb(s, face, plane, a0, a1, y, y1, -t, 0, color, mat, name='Muro')


def window(s, face, plane, a0, a1, y0, y1):
    m = (a0 + a1) / 2; ym = (y0 + y1) / 2; w = .26
    k = dict(name='Marco')
    fb(s, face, plane, a0, a0 + w, y0, y1, -.7, -.12, DARK2, **k)
    fb(s, face, plane, a1 - w, a1, y0, y1, -.7, -.12, DARK2, **k)
    fb(s, face, plane, a0 + w, a1 - w, y0, y0 + w, -.7, -.12, DARK2, **k)
    fb(s, face, plane, a0 + w, a1 - w, y1 - w, y1, -.7, -.12, DARK2, **k)
    fb(s, face, plane, m - .13, m + .13, y0 + w, y1 - w, -.6, -.2, DARK2, **k)
    fb(s, face, plane, a0 + w, a1 - w, ym - .12, ym + .12, -.58, -.26, DARK2, **k)
    fb(s, face, plane, a0 + w, a1 - w, y0 + w, y1 - w, -.65, -.42, PANE, name='Vidrio', refl=.06)


def glazing(s, face, plane, a0, a1, y0, y1, n, rails, tr=.62, ends=True, skip=None):
    """Muro cortina con n divisiones; skip = (a0, a1, y1) deja libre el hueco de una puerta."""
    xs = np.linspace(a0, a1, n + 1)
    for i, x in enumerate(xs):
        if not ends and i in (0, n):
            continue
        c = min(max(x, a0 + .14), a1 - .14)
        yb = skip[2] if skip and skip[0] - .2 < c < skip[1] + .2 else y0
        if y1 - yb > .3:
            fb(s, face, plane, c - .14, c + .14, yb, y1, -.4, .06, DARK2, name='Parteluz')
    def split(ya):
        if skip and ya < skip[2]:
            return [(a0, skip[0]), (skip[1], a1)]
        return [(a0, a1)]
    for r in rails:
        ya, h = r if isinstance(r, tuple) else (r, .24)
        for b0, b1 in split(ya):
            if b1 - b0 > .3:
                fb(s, face, plane, b0 + .02, b1 - .02, ya, ya + h, -.34, 0 if h < .5 else .14, DARK2 if h < .5 else DARK, name='Travesano')
    g = dict(mat='Glass', tr=tr, refl=.08, name='Vidrio', shadow=False)
    if skip:
        for b0, b1 in ((a0, skip[0]), (skip[1], a1)):
            if b1 - b0 > .3:
                fb(s, face, plane, b0, b1, y0, skip[2], -.22, -.12, GLASS, **g)
        fb(s, face, plane, a0, a1, skip[2], y1, -.22, -.12, GLASS, **g)
    else:
        fb(s, face, plane, a0, a1, y0, y1, -.22, -.12, GLASS, **g)


def door(s, face, plane, a0, a1, y0, y1):
    """Puerta doble de vidrio. Las hojas no colisionan: se entra caminando."""
    with s.group('Puerta'):
        P = .45
        fb(s, face, plane, a0, a0 + P, y0, y1, -.5, .16, LIGHT, name='Jamba')
        fb(s, face, plane, a1 - P, a1, y0, y1, -.5, .16, LIGHT, name='Jamba')
        fb(s, face, plane, a0 + P, a1 - P, y1 - .35, y1, -.5, .12, DARK, name='Dintel')
        m = (a0 + a1) / 2
        for b0, b1, h in ((a0 + P, m - .03, m - .55), (m + .03, a1 - P, m + .35)):
            k = dict(name='Hoja', collide=False); t = .22; e = y1 - .35
            fb(s, face, plane, b0, b0 + t, y0, e, -.3, .02, DARK2, **k)
            fb(s, face, plane, b1 - t, b1, y0, e, -.3, .02, DARK2, **k)
            fb(s, face, plane, b0 + t, b1 - t, y0, y0 + .4, -.3, .02, DARK2, **k)
            fb(s, face, plane, b0 + t, b1 - t, e - .25, e, -.3, .02, DARK2, **k)
            fb(s, face, plane, b0 + t, b1 - t, y0 + .4, e - .25, -.2, -.1, GLASS, 'Glass', tr=.55, refl=.08, name='Vidrio', collide=False, shadow=False)
            fb(s, face, plane, h, h + .2, y0 + 2.2, y0 + 3.9, .06, .26, (28, 28, 32), 'Metal', name='Manija', collide=False)


def ring(s, x0, x1, z0, z1, y0, y1, t, color, mat='SmoothPlastic', name='Cornisa'):
    s.box(x0, x1, y0, y1, z1 - t, z1, color, mat, name=name)
    s.box(x0, x1, y0, y1, z0, z0 + t, color, mat, name=name)
    s.box(x0, x0 + t, y0, y1, z0 + t, z1 - t, color, mat, name=name)
    s.box(x1 - t, x1, y0, y1, z0 + t, z1 - t, color, mat, name=name)


def railing(s, a, b, y=33.):
    a, b = np.array(a, float), np.array(b, float)
    L = np.linalg.norm(b - a); n = max(1, round(L / 2.3))
    for i in range(n + 1):
        q = a + (b - a) * i / n
        s.box(q[0] - .13, q[0] + .13, y, y + 1.86, q[1] - .13, q[1] + .13, DARK, name='Poste')
    ux = abs(b[0] - a[0]) > abs(b[1] - a[1])
    for h, t, w in ((1.8, .24, .19), (1.18, .2, .09), (.55, .2, .09)):
        x0, x1 = sorted((a[0], b[0])); z0, z1 = sorted((a[1], b[1]))
        e = .19 if h == 1.8 else 0
        if ux: s.box(x0 - e, x1 + e, y + h, y + h + t, z0 - w, z1 + w, DARK, name='Baranda')
        else: s.box(x0 - w, x1 + w, y + h + (.02 if e else 0), y + h + t + (.02 if e else 0), z0 + e, z1 - e, DARK, name='Baranda')


def text3d(s, text, x0, x1, y0, y1, zface, depth, color, font):
    """Letras en relieve hechas con cunas, a partir del contorno de una tipografia."""
    f = TTFont(font); gs = f.getGlyphSet(); cm = f.getBestCmap(); adv = 0; glyphs = []
    for ch in text:
        g = cm[ord(ch)]; pen = DecomposingRecordingPen(gs); gs[g].draw(pen)
        cs, cur = [], []
        for op, a in pen.value:
            if op == 'moveTo': cur = [a[0]]
            elif op == 'lineTo': cur.append(a[0])
            elif op == 'qCurveTo':
                q = list(a); P = cur[-1]
                for i in range(len(q) - 1):
                    c = q[i]; e = q[i + 1] if i == len(q) - 2 else ((q[i][0] + q[i + 1][0]) / 2, (q[i][1] + q[i + 1][1]) / 2)
                    for t in (.5, 1.):
                        cur.append(tuple((1 - t) ** 2 * P[j] + 2 * t * (1 - t) * c[j] + t * t * e[j] for j in (0, 1)))
                    P = e
            elif op == 'curveTo':
                P = cur[-1]
                for t in (.25, .5, .75, 1.):
                    cur.append(tuple((1 - t) ** 3 * P[j] + 3 * t * (1 - t) ** 2 * a[0][j] + 3 * t * t * (1 - t) * a[1][j] + t ** 3 * a[2][j] for j in (0, 1)))
            elif op == 'closePath':
                if np.hypot(cur[0][0] - cur[-1][0], cur[0][1] - cur[-1][1]) < 1: cur.pop()
                cs.append(cur)
        glyphs.append((adv, cs)); adv += gs[g].width
    pts = np.array([(p[0] + a, p[1]) for a, cs in glyphs for c in cs for p in c])
    lo, hi = pts.min(0), pts.max(0)
    area = lambda c: sum(c[i - 1][0] * c[i][1] - c[i][0] * c[i - 1][1] for i in range(len(c))) / 2
    for ch, (a, cs) in zip(text, glyphs):
        cs = sorted(cs, key=lambda c: -abs(area(c)))      # contorno exterior primero, luego huecos
        V = np.array([q for c in cs for q in c], float); ends = np.cumsum([len(c) for c in cs]).astype(np.uint32)
        T = mapbox_earcut.triangulate_float64(V, ends).reshape(-1, 3)
        W = np.stack([x0 + (V[:, 0] + a - lo[0]) / (hi[0] - lo[0]) * (x1 - x0), y0 + (V[:, 1] - lo[1]) / (hi[1] - lo[1]) * (y1 - y0), np.full(len(V), zface)], 1)
        with s.group('Letra ' + ch):
            for t in T:
                s.tri(*W[t], (0, 0, 1), depth, color, name='Letra', collide=False, shadow=False)


def hvac(s, x, z, y=32.3, w=6, d=5, h=3.4):
    with s.group('Aire acondicionado'):
        s.box(x, x + w, y, y + .3, z, z + d, DARK, name='Base')
        s.box(x + .1, x + w - .1, y + .3, y + h, z + .1, z + d - .1, (188, 194, 203), 'Metal', name='Cuerpo')
        s.box(x - .1, x + w + .1, y + h, y + h + .25, z - .1, z + d + .1, (165, 171, 181), 'Metal', name='Tapa')
        for i in range(2):
            a = x + .5 + i * (w - .8) / 2
            s.box(a, a + (w - 1.8) / 2, y + .8, y + h - .5, z + d - .1, z + d, (96, 105, 120), name='Rejilla')
            for j in range(4):
                s.box(a, a + (w - 1.8) / 2, y + 1 + j * .5, y + 1.12 + j * .5, z + d, z + d + .08, (205, 210, 216), name='Lama')
            s.cyl((x + w * (.27 + .46 * i), y + h + .32, z + d / 2), 1.05, .2, 'y', (70, 74, 82), name='Ventilador')


def bed(s, x, z, y):
    with s.group('Camilla'):
        s.box(x, x + 2.4, y + 1.3, y + 1.6, z, z + 6, METAL, 'Metal', name='Marco')
        s.box(x + .1, x + 2.3, y + 1.6, y + 2.05, z + .1, z + 5.9, (150, 205, 190), 'Fabric', name='Colchon')
        s.box(x + .4, x + 2, y + 2.05, y + 2.35, z + .3, z + 1.5, WHITE, 'Fabric', name='Almohada')
        for a in (x + .1, x + 2.1):
            for b in (z + .2, z + 5.6):
                s.box(a, a + .2, y, y + 1.3, b, b + .2, METAL, 'Metal', name='Pata')


def chairs(s, x, z, y, n, face=1):
    with s.group('Sillas'):
        for i in range(n):
            a = x + i * 2.1
            s.box(a, a + 1.8, y + 1.2, y + 1.45, z, z + 1.7, (62, 110, 170), name='Asiento')
            b = z - .25 if face > 0 else z + 1.7
            s.box(a, a + 1.8, y + 1.2, y + 3, b, b + .25, (62, 110, 170), name='Respaldo')
        s.box(x + .2, x + n * 2.1 - .5, y + .9, y + 1.2, z + .7, z + 1, DARK2, 'Metal', name='Barra')
        for a in (x + .5, x + n * 2.1 - 1):
            s.box(a, a + .25, y, y + .9, z + .7, z + 1, DARK2, 'Metal', name='Pata')


def lamp_panel(s, x, z, y, r=26):
    s.box(x - 2, x + 2, y - .12, y, z - 1, z + 1, (250, 248, 238), 'Neon', name='Panel de luz', shadow=False, extra=dict(light=(r, .7)))


def build(s, font):
    RX = [15.9, 21.6, 27.55]                       # base de cada fila de ventanas (alto 2.85)
    rows = [(y, y + 2.85) for y in RX]
    with s.group('Hospital'):
        # ---------------------------------------------------------- torre principal
        with s.group('Fachada frontal'):
            cr = [-45.5, -40, -34.4, -28.75, -23.1, -17.35, -11.25, -5.6]
            H = [(x, x + 3, a, b) for x in cr for a, b in rows]
            wall(s, '+z', 0, -47.2, 0, 14.9, 31.7, H)
            cl = [-75.6, -70.9, -66.2]
            H2 = [(x, x + 2.75, a, b) for x in cl for a, b in rows]
            wall(s, '+z', 0, -78, -62.6, 14.9, 31.7, H2)
            for h in H + H2:
                with s.group('Ventana'): window(s, '+z', 0, *h)
            # marco en L que rodea la esquina derecha
            fb(s, '+z', 0, -13.8, -12.3, 19.5, 31.7, 0, .5, DARK, name='Moldura')
            fb(s, '+z', 0, -12.3, 0, 19.5, 20.8, 0, .5, DARK, name='Moldura')
            s.box(0, .5, 19.5, 20.8, -21.4, .5, DARK, name='Moldura')
            s.box(0, .5, 20.8, 31.7, -21.4, -19.9, DARK, name='Moldura')
        with s.group('Fachada lateral derecha'):
            ce = [-3.1, -8.1, -13.1, -17.8, -25.0, -31.0]
            H = [(z - 1.3, z + 1.3, a, b) for z in ce for a, b in rows]
            wall(s, '+x', 0, -35.6, -1, 14.9, 31.7, H)
            for h in H:
                with s.group('Ventana'): window(s, '+x', 0, *h)
        with s.group('Fachada lateral izquierda'):
            H = [(z - 1.4, z + 1.4, a, b) for z in (-5, -11, -17, -23, -30) for a, b in rows]
            wall(s, '-x', -78, -35.6, -1, 14.9, 31.7, H)
            for h in H:
                with s.group('Ventana'): window(s, '-x', -78, *h)
            H = [(z - 2, z + 2, 5, 9.5) for z in (-8, -18, -28)]
            wall(s, '-x', -78, -35.6, -1, 0, 14.9, H)
            for h in H:
                with s.group('Ventana'): window(s, '-x', -78, *h)
            fb(s, '-x', -78, -36.6, 0, 0, 1.4, 0, .25, DARK, name='Zocalo')
        with s.group('Fachada trasera'):
            xs = [-74 + i * 6.1 for i in range(12)]
            H = [(x, x + 3, a, b) for x in xs for a, b in rows]
            wall(s, '-z', -36.6, -78, 0, 14.9, 31.7, H)
            for h in H:
                with s.group('Ventana'): window(s, '-z', -36.6, *h)
            H = [(x, x + 4, 5, 9.5) for x in (-72, -60, -48, -36, -24, -12)]
            wall(s, '-z', -36.6, -78, 0, 0, 14.9, H)
            for h in H:
                with s.group('Ventana'): window(s, '-z', -36.6, *h)
            fb(s, '-z', -36.6, -78, 0, 0, 1.4, 0, .25, DARK, name='Zocalo')
        with s.group('Muro cortina'):
            glazing(s, '+z', -.7, -57.8, -47.2, 14.9, 31.7, 5, [15, (20.4, .3), 21.4, (26, .3), 27, 31.4], tr=.45)
            s.box(-57.8, -47.2, 14.9, 31.4, -6.4, -6, (150, 156, 168), name='Fondo')
            for y in (20.2, 25.8): s.box(-57.8, -47.2, y, y + .5, -6, -1.2, (178, 180, 188), 'Concrete', name='Losa')
            s.box(-47.2, -46.7, 14.9, 31.4, -6.4, -1, CREAM, 'Plaster', name='Muro')
        with s.group('Torre oscura'):
            X0, X1 = -62.6, -57.8
            s.box(X0, X1, 14.9, 38.2, -1.8, .7, DARK, name='Pilar')
            s.box(X0, X1, 14.9, 38.2, -21.2, -20, DARK, name='Pilar')
            s.box(X0, X1, 37.1, 38.2, -20, -1.8, DARK, name='Viga')
            s.box(X0 + .35, X1 - .35, 14.9, 37.1, -20, -1.8, (214, 217, 222), 'Plaster', name='Panel')
            s.box(-57.8, -50.6, 32.3, 36.1, -20.6, -11, CREAM, 'Plaster', name='Caseta')
            s.box(-57.8, -50.3, 36.1, 36.5, -20.9, -10.7, LIGHT, name='Techo caseta')
            for x in (-56.6, -53.6):
                with s.group('Ventana'):
                    s.box(x, x + 2.2, 33.2, 35.4, -11, -10.88, WHITE, name='Marco')
                    s.box(x + .2, x + 2, 33.4, 35.2, -10.88, -10.82, (150, 170, 190), name='Vidrio', refl=.1)
                    s.box(x + .2, x + 2, 34.22, 34.4, -10.82, -10.76, WHITE, name='Marco')
        with s.group('Cornisa y azotea'):
            y0, y1, o, t = 31.7, 33, .45, 1.4
            s.box(-78 - o, -62.6, y0, y1, o - t, o, DARK, name='Cornisa')
            s.box(-57.8, o, y0, y1, o - t, o, DARK, name='Cornisa')
            s.box(-78 - o, o, y0, y1, -36.6 - o, -36.6 - o + t, DARK, name='Cornisa')
            s.box(-78 - o, -78 - o + t, y0, y1, -36.6 - o + t, o - t, DARK, name='Cornisa')
            s.box(o - t, o, y0, y1, -36.6 - o + t, o - t, DARK, name='Cornisa')
            s.box(-77.05, -62.25, 31.72, 32.3, -35.65, -.95, ROOF, 'Concrete', name='Losa')
            s.box(-58.15, -.95, 31.72, 32.3, -35.65, -.95, ROOF, 'Concrete', name='Losa')
            s.box(-62.25, -58.15, 31.72, 32.3, -35.65, -21.2, ROOF, 'Concrete', name='Losa')
        with s.group('Baranda'):
            railing(s, (-77.9, -.1), (-62.9, -.1)); railing(s, (-57.5, -.1), (-18.9, -.1))
            railing(s, (-.2, -.6), (-.2, -36.4)); railing(s, (-2.5, -36.4), (-75.6, -36.4)); railing(s, (-77.9, -36.4), (-77.9, -2.4))
        with s.group('Letrero HOSPITAL'):
            s.box(-18.6, -.55, 33, 36.35, -.25, .3, (66, 61, 69), name='Tablero')
            text3d(s, 'HOSPITAL', -18, -1.15, 33.4, 35.95, .62, .32, (243, 244, 248), font)
            for x in (-16, -9.5, -3): s.beam((x, 32.3, -2.6), (x, 35.6, -.35), .25, .25, DARK2, 'Metal', name='Soporte')
        with s.group('Paneles solares'):
            for i in range(3):
                x = -48.7 + i * 3.9; f = Frame((x + 1.85, 34.45, -28.9), rot(x=27))
                s.box(-1.85, 1.85, -.12, .06, -2.3, 2.3, (212, 218, 226), 'Metal', f, name='Marco')
                for a in range(3):
                    for b in range(4):
                        s.box(-1.72 + a * 1.16, -1.72 + a * 1.16 + 1.1, .06, .13, -2.17 + b * 1.1, -2.17 + b * 1.1 + 1.04, (30, 52, 104), 'SmoothPlastic', f, name='Celda', refl=.08)
                for a in (-1.4, 1.4):
                    s.box(x + 1.85 + a - .1, x + 1.85 + a + .1, 32.3, 35.2, -30.7, -30.5, DARK2, 'Metal', name='Soporte')
                    s.box(x + 1.85 + a - .1, x + 1.85 + a + .1, 32.3, 33.4, -27.2, -27, DARK2, 'Metal', name='Soporte')
        hvac(s, -17.2, -34.6); hvac(s, -10.4, -34.6); hvac(s, -45.8, -20, w=5.4, d=4.4, h=3.9)
        # ---------------------------------------------------------- planta baja
        with s.group('Planta baja'):
            fb(s, '+z', 0, -49, .5, 13.2, 14.9, -1.2, .5, DARK, name='Banda')
            s.box(-1.2, .5, 13.2, 14.9, -37.1, -1.2, DARK, name='Banda')
            s.box(-77, -1.2, 13.9, 14.88, -35.6, -1.2, (196, 198, 204), 'Concrete', name='Losa techo')
            for a, b in ((-48, -45.4), (-36.9, -34.5), (-25.5, -23.2), (-13.9, -11.7), (-2.4, 0)):
                s.box(a, b, 1.6, 13.2, -1.6, 0, CREAM, 'Plaster', name='Pilar')
                s.box(a - .15, b + .15, .2, 1.6, -1.7, .15, DARK, name='Base pilar')
            R = [3.4, 5.9, (7.35, .85), 11.9]
            glazing(s, '+z', -.6, -45.4, -36.9, .5, 13.2, 4, R)
            glazing(s, '+z', -.6, -34.5, -25.5, .5, 13.2, 4, [5.9, (7.35, .85), 11.9], skip=(-33.1, -26.9, 6.7))
            door(s, '+z', -.6, -33.1, -26.9, .5, 6.7)
            glazing(s, '+z', -.6, -23.2, -13.9, .5, 13.2, 4, R)
            glazing(s, '+z', -.6, -11.7, -2.4, .5, 13.2, 4, R)
            for a, b in ((-45.4, -36.9), (-23.2, -13.9), (-11.7, -2.4)): s.box(a + .15, b - .15, .2, .8, -1.3, -.2, DARK, name='Zocalo')
            s.box(-35.3, -24.7, 7.75, 8.55, -.3, 4.6, DARK, name='Marquesina entrada')
            # costado bajo la marquesina de ambulancias
            H = [(-33.4, -26.4, 2.4, 10.6), (-16.4, -9.2, 2.4, 10.6)]
            wall(s, '+x', 0, -35.6, -24.5, 2.4, 10.6, H[:1]); wall(s, '+x', 0, -18.3, -4.6, 2.4, 10.6, H[1:])
            wall(s, '+x', 0, -24.5, -18.3, 7.2, 10.6, [])
            wall(s, '+x', 0, -35.6, -4.6, 10.6, 13.2, [])
            for h in H: glazing(s, '+x', -.2, *h, 6, [2.4, 6.3, 10.36], tr=.35)
            wall(s, '+x', 0, -35.6, -24.5, 1.6, 2.4, []); wall(s, '+x', 0, -18.3, -4.6, 1.6, 2.4, [])
            s.box(-1, .15, .2, 1.6, -36.75, -24.5, DARK, name='Zocalo'); s.box(-1, .15, .2, 1.6, -18.3, -4.6, DARK, name='Zocalo')
            door(s, '+x', 0, -24.5, -18.3, .5, 7.2)
            glazing(s, '+x', -.6, -4.6, -1.7, .5, 13.2, 1, [7.35], ends=False)
            # muro que separa del ala izquierda
            wall(s, '+z', 0, -78, -48, 0, 14.8, [(-66, -58, 0, 8)])
            fb(s, '+z', 0, -78, -72.5, 0, 1.4, 0, .2, DARK, name='Zocalo')
        with s.group('Interior'):
            s.box(-77, -.4, .02, .5, -35.6, -.3, (186, 188, 196), 'Concrete', name='Piso')
            s.box(-66, -58, .02, .48, -.3, .1, (186, 188, 196), 'Concrete', name='Umbral')
            s.box(-77, -1, 7.4, 8, -35.6, -13, (190, 192, 200), 'Concrete', name='Entrepiso')
            s.box(-77, -1, .5, 7.4, -27.4, -27, CREAM, 'Plaster', name='Tabique'); s.box(-77, -1, 8, 13.9, -27.4, -27, CREAM, 'Plaster', name='Tabique')
            for x in (-68, -54, -40, -26, -12):
                for y in (.5, 8):
                    if y == .5 and x in (-40,): continue
                    s.box(x, x + 3, y, y + 5.4, -27, -26.85, (176, 140, 104), 'Wood', name='Puerta interior')
                    s.box(x + 2.45, x + 2.65, y + 2.4, y + 2.6, -26.85, -26.7, METAL, 'Metal', name='Perilla')
            for x in np.arange(-76.5, -32.4, 3.): s.box(x, x + .15, 8, 10.6, -13.3, -13.15, METAL, 'Metal', name='Poste')
            for x in np.arange(-28.4, -1.4, 3.): s.box(x, x + .15, 8, 10.6, -13.3, -13.15, METAL, 'Metal', name='Poste')
            for a, b in ((-76.9, -32.2), (-28.5, -1.1)):
                s.box(a, b, 10.6, 10.8, -13.35, -13.1, METAL, 'Metal', name='Pasamanos')
                s.box(a, b, 8.3, 10.4, -13.26, -13.19, GLASS, 'Glass', tr=.7, name='Vidrio', shadow=False)
            with s.group('Escalera'):
                for i in range(12): s.box(-43.5 + i * .95, -43.5 + (i + 1) * .95, .5, .5 + (i + 1) * .625, -12.9, -8.6, (206, 208, 214), 'Concrete', name='Escalon')
                s.box(-32.1, -28.6, 7.42, 7.98, -13, -8.6, (206, 208, 214), 'Concrete', name='Descanso')
            with s.group('Barandal descanso'):
                s.box(-28.75, -28.6, 7.98, 10.6, -12.9, -8.6, GLASS, 'Glass', tr=.6, name='Vidrio', shadow=False); s.box(-28.8, -28.55, 10.6, 10.8, -13.05, -8.55, METAL, 'Metal', name='Pasamanos')
                s.box(-32.1, -28.8, 7.98, 10.6, -8.75, -8.6, GLASS, 'Glass', tr=.6, name='Vidrio', shadow=False); s.box(-32.1, -28.8, 10.6, 10.8, -8.8, -8.55, METAL, 'Metal', name='Pasamanos')
                s.beam((-43.2, 3.9, -8.7), (-32.1, 10.7, -8.7), .2, .2, METAL, 'Metal', name='Pasamanos')
                for i in (0, 4, 8): s.box(-43.1 + i * .95, -42.95 + i * .95, .5 + (i + 1) * .625, 3.95 + i * .582, -8.77, -8.63, METAL, 'Metal', name='Poste')
            with s.group('Recepcion'):
                s.box(-24, -13, .5, 3.6, -18, -16.6, (222, 196, 140), 'Wood', name='Mostrador'); s.box(-24.2, -12.8, 3.6, 3.85, -18.2, -16.2, WHITE, name='Cubierta')
                for x in (-22, -16.5):
                    s.box(x, x + 1.8, 4.3, 5.5, -17.7, -17.55, (25, 28, 34), name='Monitor'); s.box(x + .75, x + 1.05, 3.85, 4.3, -17.72, -17.5, (25, 28, 34), name='Base monitor')
                s.box(-19.4, -17.6, 9.2, 11, -27, -26.8, WHITE, name='Placa'); s.box(-18.75, -18.25, 9.4, 10.8, -26.8, -26.7, (214, 48, 48), name='Cruz'); s.box(-19.2, -17.8, 9.85, 10.35, -26.78, -26.68, (214, 48, 48), name='Cruz')
            chairs(s, -11, -6, .5, 4); chairs(s, -22.5, -8, .5, 3); bed(s, -41.5, -7.6, .5); bed(s, -8, -21.5, 8); bed(s, -13, -21.5, 8)
            s.box(-10, -5, 8, 11.3, -26.6, -25, (235, 205, 130), 'Wood', name='Estante')
            for x in (-70, -52, -38, -24, -10):
                lamp_panel(s, x, -7, 13.9)
                lamp_panel(s, x, -20, 13.9, 16); lamp_panel(s, x, -20, 7.4, 16)
        # ---------------------------------------------------------- ala izquierda
        with s.group('Ala izquierda'):
            W0, W1, Z1 = -72.3, -54.4, 29.2
            rw = [(13.95, 16.85), (8.2, 11.1)]; cw = [-70.3, -64.8, -59.3]
            H = [(x, x + 2.8, a, b) for x in cw for a, b in rw]
            wall(s, '+z', Z1, W0, W1, 7.3, 18, H)
            B = [(x, x + 2.8, 2.2, 5.05) for x in cw]
            wall(s, '+z', Z1, W0, W1, 0, 7.3, B, DARK, 'SmoothPlastic')
            for h in H + B:
                with s.group('Ventana'): window(s, '+z', Z1, *h)
            zz = [2.5, 8.5, 14.5, 20.5]
            H = [(z, z + 2.8, a, b) for z in zz for a, b in rw]
            wall(s, '-x', W0, 0, Z1 - 1, 7.3, 18, H)
            B = [(z, z + 2.8, 2.2, 5.05) for z in zz]
            wall(s, '-x', W0, 0, Z1 - 1, 0, 7.3, B, DARK, 'SmoothPlastic')
            for h in H + B:
                with s.group('Ventana'): window(s, '-x', W0, *h)
            s.box(W1 - 1, W1, 13.6, 18, 5, Z1 - 1, CREAM, 'Plaster', name='Muro'); s.box(W1 - 1, W1, 7.3, 13.6, 25.7, Z1 - 1, CREAM, 'Plaster', name='Muro'); s.box(W1 - 1, W1, 0, 7.3, 25.7, Z1 - 1, DARK, name='Muro')
            s.box(W0 + 1, W1 - 1, 15.4, 18, 5, 6, CREAM, 'Plaster', name='Muro')
            ring(s, W0 - .45, W1 + .45, 4.6, Z1 + .45, 18, 19.3, 1.5, DARK)
            s.box(W0 + .5, W1 - .5, 17.9, 18.45, 6.05, Z1 - .5, ROOF, 'Concrete', name='Losa')
            s.box(W0 + 1, W1 - 1, 13.6, 14.1, .02, Z1 - 1, (196, 198, 204), 'Concrete', name='Cielo')
            s.box(W0 + 1, -49.6, 14.4, 15.2, .02, 4.98, ROOF, 'Concrete', name='Techo bajo')
            s.box(W1, -51, 14.4, 15.2, 4.98, 25.7, ROOF, 'Concrete', name='Techo bajo')
            for z in (6, 13, 20): s.box(W1 - .9, W1 - .1, .5, 13.6, z, z + .8, CREAM, 'Plaster', name='Columna')
        with s.group('Entrada de vidrio'):
            F = -49
            s.box(-54.4, F, 0, 15.4, 25.7, 27.8, DARK, name='Pilar')
            s.box(-51.2, F, 0, 15.4, .5, 3.6, DARK, name='Pilar')
            s.box(-51, F, 13.5, 15.4, 3.6, 25.7, DARK, name='Viga')
            glazing(s, '+x', F - .5, 3.6, 25.7, .3, 13.5, 11, [3.2, 5.9, (7.3, 1.1), 12.4], skip=(13.65, 19.68, 7.1))
            s.box(-50.2, F - .3, 0, .55, 3.6, 13.65, DARK, name='Zocalo'); s.box(-50.2, F - .3, 0, .55, 19.68, 25.7, DARK, name='Zocalo')
            door(s, '+x', F - .5, 13.65, 19.68, .4, 7.1)
            s.box(W0 + 1, -51.2, .02, .4, .1, 25.7, (186, 188, 196), 'Concrete', name='Piso')
            s.box(-51.2, F - .3, .02, .4, 13.65, 19.68, (186, 188, 196), 'Concrete', name='Piso')
            s.box(-51.2, -50.2, .02, .4, 3.6, 13.65, (186, 188, 196), 'Concrete', name='Piso'); s.box(-51.2, -50.2, .02, .4, 19.68, 25.7, (186, 188, 196), 'Concrete', name='Piso')
            with s.group('Mostrador'):
                s.box(-70, -68.4, .4, 3.4, 10, 19, (222, 196, 140), 'Wood', name='Mostrador'); s.box(-70.2, -68, 3.4, 3.65, 9.8, 19.2, WHITE, name='Cubierta')
            chairs(s, -65, 2, .4, 4); chairs(s, -63, 23.4, .4, 3, -1)
            for x, z in ((-64, 7), (-64, 20), (-57, 13.5)): lamp_panel(s, x, z, 13.6)
        # ---------------------------------------------------------- marquesina de ambulancias
        with s.group('Marquesina ambulancias'):
            X0, X1, Z0, Z1 = .5, 26.9, -31.2, -4.8
            for a, b, c, d in ((X0, X1, Z1 - 1.3, Z1), (X0, X1, Z0, Z0 + 1.3), (X1 - 1.3, X1, Z0 + 1.3, Z1 - 1.3)):
                s.box(a, b, 11.85, 13.19, c, d, DARK, name='Cornisa')
            s.box(X0, X1 - 1.3, 11.87, 12.5, Z0 + 1.3, Z1 - 1.3, (66, 66, 80), name='Techo')
            s.box(X0, X1 - .5, 10.95, 11.85, Z1 - 1.9, Z1 - .5, CREAM, 'Plaster', name='Viga')
            s.box(X0, X1 - .5, 10.95, 11.85, Z0 + .5, Z0 + 1.9, CREAM, 'Plaster', name='Viga')
            s.box(X1 - 1.9, X1 - .5, 10.95, 11.85, Z0 + 1.9, Z1 - 1.9, CREAM, 'Plaster', name='Viga')
            for z in (Z1 - 2.5, Z0 + .6):
                s.box(X1 - 2.4, X1 - .6, 2, 10.95, z, z + 1.9, CREAM, 'Plaster', name='Columna')
                s.box(X1 - 2.55, X1 - .45, -.3, 2, z - .15, z + 2.05, DARK, name='Base columna')
            s.box(.02, 1.6, 1.6, 10.95, Z1 - 2.4, Z1 - .6, CREAM, 'Plaster', name='Columna'); s.box(.15, 1.75, .02, 1.6, Z1 - 2.55, Z1 - .45, DARK, name='Base columna')
            for x in (8, 18.4): lamp_panel(s, x, -18, 11.87, 22)
