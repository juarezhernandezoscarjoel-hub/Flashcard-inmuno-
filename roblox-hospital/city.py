"""Calles, banquetas, vegetacion, mobiliario urbano y edificios vecinos."""
import math, random
import numpy as np
from kit import Frame, rot
from hospital import fb, ring

GRASS = (80, 128, 56); LEAF = (58, 116, 48); LEAF2 = (50, 106, 46); BUSH = (46, 98, 42); TRUNK = (106, 70, 54)
WALK = (172, 173, 182); JOINT = (128, 129, 140); ROAD = (82, 82, 92); PAINT = (236, 237, 240); PLAZA = (166, 167, 178); POLE = (146, 150, 162)
XR = [(-330, -297), (-172, -138.5), (57, 85)]     # calles a lo largo de X (rango en z)
ZR = [(-176, -143), (54, 87)]                     # calles a lo largo de Z (rango en x)
EX, EZ = (-420, 330), (-330, 210)


def roads(s):
    with s.group('Calles'):
        R = lambda *a: s.box(a[0], a[1], -1, -.35, a[2], a[3], ROAD, 'Asphalt', name='Calle')
        for z0, z1 in XR: R(*EX, z0, z1)
        for x0, x1 in ZR:
            for z0, z1 in ((-297, -172), (-138.5, 57), (85, EZ[1])): R(x0, x1, z0, z1)
        M = lambda x0, x1, z0, z1, n='Linea': s.box(x0, x1, -.38, -.29, z0, z1, PAINT, name=n, collide=False, shadow=False)
        xs = [(EX[0], ZR[0][0] - 14), (ZR[0][1] + 14, ZR[1][0] - 14), (ZR[1][1] + 14, EX[1])]
        for z0, z1 in XR:
            for a, b in xs:
                for z in (z0 + 1.2, z1 - 1.8): M(a + 1, b - 1, z, z + .6)
                n = int((b - a) // 11.3)
                for i in range(n):
                    x = a + 3 + i * 11.3
                    if z0 == 57 and -46 < x + 3 < -30: continue
                    M(x, x + 6.2, (z0 + z1) / 2 - .3, (z0 + z1) / 2 + .3)
        for x0, x1 in ZR:
            for a, b in ((-283, -187), (-120, 38), (99, EZ[1])):
                for x in (x0 + 1.2, x1 - 1.8): M(x, x + .6, a, b)
                for i in range(int((b - a) // 11.3)): M((x0 + x1) / 2 - .3, (x0 + x1) / 2 + .3, a + 3 + i * 11.3, a + 9.2 + i * 11.3)
        def zebra_x(x0, x1, z0, z1):        # cruza una calle X: franjas paralelas a X
            n = int((z1 - z0 - 2) // 4.1)
            for i in range(n + (1 if (z1 - z0 - 2) % 4.1 > 2.2 else 0)): M(x0, x1, z0 + 1.6 + i * 4.1, z0 + 3.8 + i * 4.1, 'Cebra')
        def zebra_z(x0, x1, z0, z1):
            n = int((x1 - x0 - 2) // 4.1)
            for i in range(n + (1 if (x1 - x0 - 2) % 4.1 > 2.2 else 0)): M(x0 + 1.6 + i * 4.1, x0 + 3.8 + i * 4.1, z0, z1, 'Cebra')
        zebra_x(-44.5, -31, 57, 85)
        for x0, x1 in ZR:
            zebra_z(x0, x1, -131, -122); zebra_z(x0, x1, -185, -176); zebra_z(x0, x1, -294, -285); zebra_z(x0, x1, 40.5, 51)
            for z0, z1 in XR[1:]:
                if z0 > 0 and x0 < 0: continue
                zebra_x(x0 - 12.5, x0 - 3.5, z0, z1); zebra_x(x1 + 3.5, x1 + 12.5, z0, z1)


def block(s, x0, x1, z0, z1, wl=10, wr=10, wb=10, wf=10, r=6):
    """Manzana: jardin al centro y banqueta perimetral con esquinas redondeadas."""
    T, B = .2, -1.1
    W = lambda a, b, c, d: s.box(a, b, B, T, c, d, WALK, 'Concrete', name='Banqueta')
    W(x0 + r, x1 - r, z1 - r, z1); W(x0, x1, z1 - wf, z1 - r); W(x0 + r, x1 - r, z0, z0 + r); W(x0, x1, z0 + r, z0 + wb)
    W(x0, x0 + wl, z0 + wb, z1 - wf); W(x1 - wr, x1, z0 + wb, z1 - wf)
    for x in (x0 + r, x1 - r):
        for z in (z0 + r, z1 - r):
            a, b = (x - r, x) if x == x0 + r else (x, x + r); c, d = (z - r, z) if z == z0 + r else (z, z + r)
            s.box(a, b, -1.04, -.35, c, d, ROAD, 'Asphalt', name='Calle esquina')
            s.cyl((x, (T + B) / 2 - .01, z), r, T - B - .02, 'y', WALK, 'Concrete', name='Esquina')
    s.box(x0 + wl, x1 - wr, -1.2, 0, z0 + wb, z1 - wf, GRASS, 'Grass', name='Pasto')
    J = lambda a, b, c, d: s.box(a, b, .16, .225, c, d, JOINT, 'Concrete', name='Junta', collide=False, shadow=False)
    c = 1.1
    J(x0 + r, x1 - r, z1 - c, z1 - c + .14); J(x0 + r, x1 - r, z0 + c, z0 + c + .14); J(x0 + c, x0 + c + .14, z0 + r, z1 - r); J(x1 - c, x1 - c + .14, z0 + r, z1 - r)
    n = round((x1 - x0 - wl - wr) / 9.4)
    for i in range(1, n):
        x = x0 + wl + (x1 - x0 - wl - wr) * i / n; J(x - .07, x + .07, z1 - wf + .03, z1 - c - .02); J(x - .07, x + .07, z0 + c + .16, z0 + wb - .03)
    n = round((z1 - z0 - wb - wf) / 9.4)
    for i in range(1, n):
        z = z0 + wb + (z1 - z0 - wb - wf) * i / n; J(x0 + c + .16, x0 + wl - .03, z - .07, z + .07); J(x1 - wr + .03, x1 - c - .02, z - .07, z + .07)


def tree(s, x, z, k=1., yaw=0, y=0.):
    """Arbol de bloques como los del frente del hospital."""
    f = Frame((x, y, z), rot(y=yaw)); h = .66 * k; v = .95 * k
    B = lambda a, b, c, d, e, g, col: s.box(a * h, b * h, c * v, d * v, e * h, g * h, col, 'Grass', f, name='Follaje')
    with s.group('Arbol'):
        s.box(-.6 * k, .6 * k, -.5, 4.2 * v, -.6 * k, .6 * k, TRUNK, 'Wood', f, name='Tronco')
        for sg in (-1, 1): s.beam((0, 3.7 * v, 0), (sg * 1.3 * k, 5.9 * v, .1), .7 * k, .7 * k, TRUNK, 'Wood', f, name='Rama')
        B(-3.2, 3.2, 5.6, 11.2, -3.2, 3.1, LEAF); B(-2.7, 2.6, 11.2, 13, -2.6, 2.6, LEAF); B(-4.1, 4.1, 7.4, 10.4, -2.6, 2, LEAF2)
        B(-4.9, -.8, 5.3, 9.3, 1.2, 4.6, LEAF); B(.8, 4.8, 5.6, 9.9, 1.7, 4.9, LEAF2); B(1.2, 5.1, 6.2, 9.7, -4.4, -.6, LEAF); B(-4.6, -1.2, 5.9, 9.75, -4.6, -.9, LEAF2)


def bush(s, x, z, k=1., yaw=0):
    f = Frame((x, 0, z), rot(y=yaw)); h = .82 * k; k = .95 * k
    B = lambda a, b, c, d, e, g, col: s.box(a * h, b * h, c * k, d * k, e * h, g * h, col, 'Grass', f, name='Arbusto')
    with s.group('Arbusto'):
        B(-2.6, 2.7, -.2, 3.4, -2.6, 1.6, BUSH); B(-1.9, 1.8, 3.4, 4.9, -1.9, 1.7, LEAF2); B(-3.1, -.2, -.22, 2.9, .3, 2.9, LEAF2); B(.3, 3.3, -.21, 3.15, .1, 2.6, BUSH)


def big_tree(s, x, z, k=1., seed=0):
    """Arbol grande de copa facetada (parque y fondo)."""
    rnd = random.Random(seed); f = Frame((x, 0, z), rot(y=rnd.uniform(0, 90))); g1, g2 = (56, 116, 54), (48, 104, 50)
    with s.group('Arbol grande'):
        s.beam((0, -.6, 0), (.5 * k, 9.5 * k, 0), 1.9 * k, 1.9 * k, TRUNK, 'Wood', f, name='Tronco')
        for a in (20, 140, 260):
            c, d = math.cos(math.radians(a)), math.sin(math.radians(a)); s.beam((.4 * k, 7.5 * k, 0), (4.6 * k * c, 13.5 * k, 4.6 * k * d), 1 * k, 1 * k, TRUNK, 'Wood', f, name='Rama')
        n = 9
        for i in range(n):
            a = i * 2.4; r = 5.4 * math.sqrt((i + .3) / n) * k; h = (18.6 - 4.6 * (i / n) + rnd.uniform(-.8, .8)) * k
            sz = np.array([rnd.uniform(6, 8.4), rnd.uniform(4.6, 6.2), rnd.uniform(6, 8.4)]) * k
            s.add(sz, f * Frame((r * math.cos(a), h, r * math.sin(a)), rot(rnd.uniform(-16, 16), rnd.uniform(0, 90), rnd.uniform(-16, 16))), g1 if i % 2 else g2, 'Grass', name='Follaje')


def lamp(s, x, z, d):
    """Farola; d = direccion del brazo hacia la calle."""
    f = Frame((x, .2, z), rot(y=math.degrees(math.atan2(d[0], d[1]))))
    with s.group('Farola'):
        for w, a, b in ((2.1, -.05, .3), (1.75, .3, 1.1), (1.55, 1.1, 1.9), (1.35, 1.9, 2.7)): s.box(-w / 2, w / 2, a, b, -w / 2, w / 2, POLE, 'Metal', f, name='Base')
        s.box(-.43, .43, 2.7, 11, -.43, .43, POLE, 'Metal', f, name='Poste'); s.box(-.36, .36, 11, 19.8, -.36, .36, POLE, 'Metal', f, name='Poste')
        P = [(0, 18.3, .2), (0, 19.2, 1.8), (0, 19.75, 3.6), (0, 19.9, 5.6)]
        for a, b in zip(P, P[1:]): s.beam(a, b, .42, .42, POLE, 'Metal', f, name='Brazo')
        s.box(-.65, .65, 19.55, 20.15, 5.5, 8.9, POLE, 'Metal', f, name='Cabezal'); s.box(-.5, .5, 19.46, 19.55, 5.9, 8.7, (250, 244, 222), 'Neon', f, name='Foco', shadow=False)


def signal(s, x, z, d, on='r'):
    f = Frame((x, .2, z), rot(y=math.degrees(math.atan2(d[0], d[1])))); C = (58, 60, 68)
    with s.group('Semaforo'):
        s.box(-.9, .9, -.05, .8, -.9, .9, C, 'Metal', f, name='Base'); s.box(-.38, .38, .8, 15.6, -.38, .38, C, 'Metal', f, name='Poste'); s.box(-.17, .17, 14.2, 14.55, .38, 1.6, C, 'Metal', f, name='Brazo')
        s.box(-.8, .8, 11.9, 16, 1.6, 2.7, (40, 42, 48), f=f, name='Caja')
        for i, (n, c) in enumerate((('g', (40, 190, 90)), ('y', (236, 180, 40)), ('r', (232, 58, 40)))):
            y = 12.65 + i * 1.3; lit = n == on
            s.cyl((0, y, 2.72), .48, .1, 'z', c if lit else tuple(v // 3 for v in c), 'Neon' if lit else 'SmoothPlastic', f, name='Luz'); s.box(-.55, .55, y + .5, y + .6, 2.7, 3.35, (40, 42, 48), f=f, name='Visera')


BR_TAN = (196, 164, 128); GREY = (150, 152, 164)


def cwin(s, face, pl, a, b, y0, y1, trim=(214, 216, 222), split=True):
    """Ventana de edificio vecino, montada sobre el muro."""
    w = .28
    with s.group('Ventana'):
        fb(s, face, pl, a, b, y1 - w, y1, 0, .2, trim, name='Marco'); fb(s, face, pl, a - .15, b + .15, y0 - .05, y0 + w, 0, .32, trim, name='Alfeizar')
        fb(s, face, pl, a, a + w, y0 + w, y1 - w, 0, .2, trim, name='Marco'); fb(s, face, pl, b - w, b, y0 + w, y1 - w, 0, .2, trim, name='Marco')
        fb(s, face, pl, a + w, b - w, y0 + w, y1 - w, 0, .08, (46, 58, 80), name='Vidrio', refl=.08)
        if split: ym = y0 + (y1 - y0) * .62; fb(s, face, pl, a + w, b - w, ym, ym + .2, 0, .16, trim, name='Marco')


def awning(s, face, pl, a, b, y0, y1, d, c1, c2=None):
    n = max(1, round((b - a) / 1.3)) if c2 else 1; sg = 1 if face[0] == '+' else -1; hi = ('-' if sg > 0 else '+') + face[1]
    with s.group('Toldo'):
        for i in range(n):
            p, q = a + (b - a) * i / n, a + (b - a) * (i + 1) / n; o = sorted((pl + sg * .02, pl + sg * d)); c = c1 if i % 2 == 0 or not c2 else c2
            args = (p, q, y0 + .5, y1, *o) if face[1] == 'z' else (*o, y0 + .5, y1, p, q)
            s.wedge(*args, hi, c, 'Fabric', name='Toldo'); fb(s, face, pl, p, q, y0, y0 + .5, d - .12, d, c, 'Fabric', name='Faldon')


def shopdoor(s, face, pl, a, b, h, trim=(206, 208, 214)):
    with s.group('Puerta'):
        fb(s, face, pl, a, b, h - .35, h, 0, .3, trim, name='Marco'); n = 2 if b - a > 5 else 1
        for i in range(n):
            p, q = a + (b - a) * i / n, a + (b - a) * (i + 1) / n
            fb(s, face, pl, p, p + .4, .2, h - .35, 0, .3, trim, name='Marco'); fb(s, face, pl, q - .4, q, .2, h - .35, 0, .3, trim, name='Marco')
            fb(s, face, pl, p + .4, q - .4, .2, h - .35, 0, .1, (42, 54, 74), name='Vidrio', refl=.08); fb(s, face, pl, p + .4, q - .4, h * .45, h * .45 + .25, 0, .22, trim, name='Travesano')


def building(s, name, x0, x1, z0, z1, h, color, mat='Brick', trim=GREY, band=None, box=None):
    s.box(x0, x1, -.6, h - 1.2, z0, z1, color, mat, name='Muros')
    ring(s, x0 - .5, x1 + .5, z0 - .5, z1 + .5, h - 1.6, h + .3, 1.6, trim, 'Concrete')
    s.box(x0 + 1.1, x1 - 1.1, h - 1.2, h - .7, z0 + 1.1, z1 - 1.1, (168, 169, 178), 'Concrete', name='Azotea')
    ring(s, x0 - .18, x1 + .18, z0 - .18, z1 + .18, -.5, 1.1, .6, tuple(int(c * .72) for c in color), 'Concrete', name='Zocalo')
    if band: ring(s, x0 - .22, x1 + .22, z0 - .22, z1 + .22, band, band + .9, .6, trim, 'Concrete', name='Franja')
    if box: s.box(*box[:2], h - .7, h + box[4], *box[2:4], tuple(int(c * .95) for c in trim), 'Concrete', name='Cuarto de azotea')


def buildings(s):
    G = s.group; row = lambda f, p, st, w, y0, y1, **k: [cwin(s, f, p, a, a + w, y0, y1, **k) for a in st]
    with G('Edificios'):
        with G('Edificio ladrillo claro'):
            building(s, '', -228, -192, -6.7, 32.4, 22.6, BR_TAN, trim=(120, 122, 134), band=10.6, box=(-214, -209, 2, 7, 1.6))
            row('+x', -192, [24.2, 14.8, 5.6, -3.2], 4.4, 13, 19.9); cwin(s, '+x', -192, 20.2, 29.6, 1.9, 7.6, split=False); shopdoor(s, '+x', -192, 9.6, 16.6, 7)
            awning(s, '+x', -192, 8, 17.2, 7.1, 9.6, 2.2, (156, 52, 56)); cwin(s, '+x', -192, -4.6, 5.4, 2, 8, split=False)
            row('+z', 32.4, [-223, -214, -205], 4.4, 13, 19.9); row('+z', 32.4, [-222, -208], 6, 2, 7.6)
        with G('Edificio blanco'):
            building(s, '', -231, -195.6, -114, -72.2, 22.2, (204, 207, 214), 'Concrete', trim=(134, 138, 150), band=9.9, box=(-214, -209, -92, -87, 1.7))
            row('+x', -195.6, [-79, -87.3, -95.4, -103.6, -111.4], 3.4, 12.7, 18.8); awning(s, '+x', -195.6, -100, -73.6, 6.6, 9.6, 3, (72, 124, 196), (236, 239, 244))
            cwin(s, '+x', -195.6, -83, -74, 1.6, 6.6, split=False); shopdoor(s, '+x', -195.6, -92.5, -85.5, 6.6); cwin(s, '+x', -195.6, -111, -96, 1.6, 6.6, split=False)
        with G('Edificio amarillo'):
            building(s, '', -23, 8, -224, -192, 22, (232, 208, 160), trim=(158, 156, 160), band=11, box=(-15, -10.5, -205, -200, 1.4))
            row('+z', -192, [-20.6, -13.6, -6.2, 1.1], 4, 13.4, 19.1); awning(s, '+z', -192, -21.6, -2, 7, 10.4, 2.8, (204, 44, 48))
            cwin(s, '+z', -192, -20.4, -13.2, 2.6, 7.2, split=False); cwin(s, '+z', -192, -12, -4.6, 2.2, 7.2, split=False); shopdoor(s, '+z', -192, .4, 5.4, 7.6)
            row('-x', -23, [-218, -208, -199], 4, 13.4, 19.1)
        with G('Edificio ladrillo rojo'):
            building(s, '', 8.6, 37.5, -219, -191, 31.6, (158, 74, 72), trim=(166, 168, 178), band=8.6, box=(24, 31.5, -210, -204, 5.4))
            for y in (13.2, 21.9): row('+z', -191, [10.6, 18.4, 26.2], 4.8, y, y + 5.6); row('+x', 37.5, [-197.5, -205.5, -213.5], 4.4, y, y + 5.6)
            awning(s, '+z', -191, 9.6, 23.6, 6.4, 9.6, 2.8, (206, 48, 50), (240, 240, 242)); cwin(s, '+z', -191, 10, 23, 1.6, 6.4, split=False); shopdoor(s, '+z', -191, 26, 32.6, 7.4); shopdoor(s, '+x', 37.5, -200, -194.5, 7.4)
        for nm, z0, z1, h, col, aw in (('Edificio crema derecha', -230.5, -193, 24, (226, 196, 146), (126, 178, 150)), ('Edificio naranja', -269, -231.2, 31, (190, 124, 84), (196, 66, 54)), ('Edificio turquesa', -291.5, -270.6, 31.2, (122, 168, 170), (222, 190, 140))):
            with G(nm):
                building(s, '', 97, 130, z0, z1, h, col, trim=(150, 146, 146) if 'turq' not in nm else (74, 80, 92), band=9.8, box=(108, 113, z0 + 6, z0 + 11, 2))
                n = int((z1 - z0) // 7); st = [z0 + (z1 - z0) * (i + .5) / n - 1.7 for i in range(n)]
                for y in ((13, 18.8), (21.4, 27.2)):
                    if y[1] < h - 2: row('-x', 97, st, 3.4, *y); row('+z', z1, [102, 110, 118], 3.6, *y) if 'crema' in nm else None
                m = (z0 + z1) / 2; awning(s, '-x', 97, z0 + 2, z1 - 2, 6.9, 9.6, 3, aw); cwin(s, '-x', 97, z0 + 2.6, m - 3.6, 1.6, 6.7, split=False); cwin(s, '-x', 97, m + 3.6, z1 - 2.6, 1.6, 6.7, split=False); shopdoor(s, '-x', 97, m - 2.4, m + 2.4, 6.7)
        far = [('Fondo rojo', -284, -260, -84, -53, 27, (164, 82, 84), GREY), ('Fondo verde', -310, -262, -4, 40, 27, (112, 132, 108), (110, 114, 124)), ('Fondo gris bajo', -290, -246, -36, -10, 16, (176, 178, 188), GREY),
               ('Fondo azul', -350, -310, -132, -98, 26, (150, 162, 176), (112, 118, 132)), ('Fondo cafe', -325, -257, -240, -195, 29.5, (132, 104, 96), (150, 152, 164)), ('Fondo piedra', -130.8, -90.4, -235, -194, 32, (196, 194, 188), (96, 100, 112)),
               ('Fondo ladrillo', -80, -44, -232, -196, 27, (150, 116, 102), GREY)]
        for i, (nm, x0, x1, z0, z1, h, c, t) in enumerate(far):
            with G(nm):
                building(s, '', x0, x1, z0, z1, h, c, 'Brick' if i in (0, 4, 6) else 'Concrete', trim=t, band=10, box=((x0 + x1) / 2 - 4, (x0 + x1) / 2 + 4, (z0 + z1) / 2 - 4, (z0 + z1) / 2 + 4, 4 if h > 27 else 1.6))
                for f, p, a, b in (('+z', z1, x0, x1), ('+x', x1, z0, z1)):
                    n = int((b - a) // 8)
                    for y in ((1.8, 7.6), (13, 18.4), (20, 24.6)):
                        if y[1] < h - 2: row(f, p, [a + (b - a) * (j + .5) / n - 2 for j in range(n)], 4, *y)


def small_props(s):
    with s.group('Mobiliario urbano'):
        with s.group('Contenedor'):
            s.box(-188.6, -185.6, .2, 3.2, -1.2, 2, (52, 112, 66), name='Cuerpo'); s.box(-188.8, -185.4, 3.2, 3.6, -1.4, 2.2, (42, 94, 56), name='Tapa')
        with s.group('Buzon'):
            s.box(-188, -185.8, .2, 3.6, -4.8, -2.6, (138, 58, 58), name='Cuerpo'); s.cyl((-186.9, 3.6, -3.7), 1.08, 2.18, 'z', (138, 58, 58), name='Tapa'); s.box(-185.8, -185.7, 1.9, 3.2, -4.4, -3, (222, 222, 226), name='Etiqueta')
        with s.group('Hidrante'):
            Y = (226, 200, 64); s.cyl((-2.8, 1.6, -186.4), .5, 2.8, 'y', Y, name='Cuerpo'); s.cyl((-2.8, 3.1, -186.4), .68, .3, 'y', Y, name='Tapa'); s.cyl((-2.8, 2.1, -186.4), .3, 1.7, 'x', Y, name='Toma'); s.cyl((-2.8, .32, -186.4), .75, .25, 'y', Y, name='Base')
        with s.group('Senal'):
            s.box(91.9, 92.1, .1, 7.6, -293.1, -292.9, POLE, 'Metal', name='Poste'); f = Frame((92, 9, -292.8), rot(z=45)); s.box(-1.7, 1.7, -1.7, 1.7, -.08, .08, (232, 108, 52), f=f, name='Placa'); s.box(-1.3, 1.3, -1.3, 1.3, .08, .14, (240, 138, 80), f=f, name='Placa'); s.box(91, 93, 8.8, 9.2, -292.67, -292.6, (40, 38, 40), name='Simbolo')


def build(s):
    with s.group('Ciudad'):
        with s.group('Terreno'): s.box(-1024, 1024, -5, -1.05, -1024, 1024, (96, 146, 84), 'Grass', name='Base')
        roads(s)
        with s.group('Manzanas'):
            block(s, -420, -176, -138.5, 57, wr=14); block(s, 87, 330, -138.5, 57); block(s, -143, 54, -297, -172, wf=17, wr=15); block(s, 87, 330, -297, -172); block(s, -420, -176, -297, -172)
            block(s, -143, 54, 85, 210); block(s, -420, -176, 85, 210); block(s, 87, 330, 85, 210)
        buildings(s); small_props(s)
        with s.group('Farolas'):
            for x, z, d in ((-48.9, 53.2, (0, 1)), (-139.6, 33, (-1, 0)), (-139.6, -46, (-1, 0)), (50.3, -34, (1, 0)), (50.3, -108, (1, 0)), (50.3, -186, (1, 0)), (90.7, -187, (-1, 0)), (90.7, -60, (-1, 0)), (90.7, 20, (-1, 0)), (-179.6, -60, (1, 0)), (-179.6, 45, (1, 0)), (10, 88.6, (0, -1)), (-90, 88.6, (0, -1)), (-60, -175.6, (0, 1)), (-100, -135, (0, -1))): lamp(s, x, z, d)
        with s.group('Semaforos'):
            signal(s, -138.6, 39.5, (-1, .1), 'y'); signal(s, 44.5, -134.6, (1, 0)); signal(s, 91, -280, (-.2, 1)); signal(s, 50.4, -290, (1, .2)); signal(s, 50.4, 53, (1, 0)); signal(s, 91, 88.8, (0, -1), 'g')
        with s.group('Parque'):
            for i, (x, z, k) in enumerate(((-204, -20.5, 1.05), (-208, -46, 1.08), (-236, -28, 1.02), (-240, -56, 1.05), (-32, -203, 1.02), (-170 - 75, -120, 1.1), (-60, -86, .9), (-108, -92, 1.), (120, -20, 1), (150, -90, 1.1), (110, 30, .95), (-20, 122, 1), (30, 135, 1.05), (-110, 126, 1), (-230, 120, 1.1), (130, 130, 1), (-270, 60, 1.) , (-150 - 180, -180, 1.2))): 
                if not (-20 < z - 57 < 34): big_tree(s, x, z, k, i)


def hospital_grounds(s):
    """Lote del hospital: jardines, explanada, estacionamiento y vegetacion."""
    with s.group('Terreno del hospital'):
        block(s, -143, 54, -138.5, 57, wl=10, wr=9.5, wb=11, wf=11.5)
        T = .2
        P = lambda a, b, c, d: s.box(a, b, -.8, T, c, d, PLAZA, 'Concrete', name='Explanada')
        P(-.5, 24.7, -36.6, 0); P(-49.3, 24.7, 0, 15); P(-49.3, 12.7, 15, 31.2); P(-49.4, -26.4, 31.2, 45.5)
        C = [(12.7, T, 15), (24.7, T, 15), (23.1, T, 23.2), (19.2, T, 28.3), (12.7, T, 31.2)]
        for i in range(1, 4): s.tri(C[0], C[i], C[i + 1], (0, 1, 0), 1., PLAZA, 'Concrete', name='Explanada')
        E = (112, 113, 126); e = lambda a, b, w=.22: s.beam((a[0], .1, a[1]), (b[0], .1, b[1]), w, .3, E, 'Concrete', name='Bordillo')
        Q = [(-26.3, 45.5), (-26.3, 31.35), (12.75, 31.35), (19.3, 28.4), (23.25, 23.3), (24.85, 15), (24.85, -36.6)]
        for a, b in zip(Q, Q[1:]): e(a, b)
        with s.group('Andador'):
            A = lambda a, b, c, d: s.box(a, b, .02, .45, c, d, (174, 175, 186), 'Concrete', name='Andador')
            A(-49.28, -22.8, -.3, 13); A(-22.8, 2.2, 10.2, 13); A(-.3, 2.2, .3, 10.2); A(-22.8, -.3, -.3, .9)
            s.box(-22.8, -.3, .1, .42, .9, 10.2, GRASS, 'Grass', name='Jardinera')
            for a, b in (((-48.9, 13.05), (2.3, 13.05)), ((2.27, 13), (2.27, .3))): s.beam((a[0], .24, a[1]), (b[0], .24, b[1]), .12, .4, E, 'Concrete', name='Bordillo')
        with s.group('Estacionamiento'):
            L = (174, 175, 184); s.box(-121, -75.5, -.7, .12, -44, 30, L, 'Concrete', name='Piso'); s.box(-98.5, -80.4, -.7, .12, 30, 45.5, L, 'Concrete', name='Entrada')
            for a, b in (((-98.6, 45.5), (-98.6, 30.1)), ((-98.6, 30.1), (-121.1, 30.1)), ((-121.1, 30.1), (-121.1, -44)), ((-80.3, 45.5), (-80.3, 30.1)), ((-80.3, 30.1), (-75.4, 30.1)), ((-75.4, 30.1), (-75.4, -44))): e(a, b)
            M = lambda a, b, c, d: s.box(a, b, .08, .165, c, d, PAINT, name='Linea', collide=False, shadow=False)
            for z in (27, 16.4, 5.8, -4.8, -15.4, -26, -36.6): M(-119.5, -103, z - .25, z + .25)
            M(-97, -82.7, 40.6, 41.2); M(-97, -96.5, 36, 40.6)
            for z in (24, 10, -4, -18): M(-86.5, -86, z - 3, z + 3)
        car = __import__('vehicles').car
        with s.group('Autos'): car(s, -111.8, 21.4, (62, 108, 172)); car(s, -111.8, 10.9, (62, 108, 172)); car(s, -111.8, .4, (228, 230, 234)); car(s, -111.8, -20.7, (150, 52, 54))
        with s.group('Jardin'):
            tree(s, -17.5, 40.6, 1.08, -14); bush(s, -22.6, 40.2, .98, -10); bush(s, -15.2, 34.4, 1.05, -14)
            tree(s, -60.6, 34.8, 1., -10); bush(s, -53.2, 40.2, 1., -12); bush(s, -53.8, 32.2, 1.05, -8)
            tree(s, -112.6, 34.4, .98, -20)
            for x, z, k in ((-104.5, 33.6, .85), (-108.3, 32.2, .8), (-124.2, 26, .9), (-124.8, 18, .85), (-124.4, 9, .9), (-124.8, -1, .85), (-124.2, -12, .9), (-124.6, -24, .85)): bush(s, x, z, k, x * 7 % 30 - 15)
            with s.group('Jardinera frontal'):
                n = len(s.parts); tree(s, -3.9, 6.4, .92, -8); bush(s, -19.6, 5.4, .95, -8); bush(s, -10.6, 6.4, .95, -10)
                for p in s.parts[n:]: p['pos'][1] += .35
