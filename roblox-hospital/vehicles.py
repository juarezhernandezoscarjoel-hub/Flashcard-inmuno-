"""Ambulancias, autos y personajes."""
import math
import numpy as np
from kit import Frame, rot

W = (242, 243, 246); BLK = (30, 31, 36); RED = (206, 38, 42); GL = (38, 44, 56)


def wheel(s, f, x, z, r, w=.85):
    s.cyl((x, r, z), r, w, 'x', (28, 28, 31), 'Rubber', f, name='Llanta')
    s.cyl((x + math.copysign(.03, x), r, z), r * .6, w + .02, 'x', (190, 193, 200), 'Metal', f, name='Rin')
    s.cyl((x + math.copysign(.06, x), r, z), r * .22, w + .04, 'x', (90, 92, 98), 'Metal', f, name='Tapa')


def ambulance(s, x, z, lights=(RED, (44, 62, 120), RED)):
    f = Frame((x, .2, z)); B = lambda *a, **k: s.box(*a[:7], *a[7:], f=f, **k)
    with s.group('Ambulancia'):
        # chasis y cabina (el frente mira a +Z, z=0 es la parrilla)
        B(-3, 3, .75, 1.35, -16.6, -.3, BLK, name='Chasis')
        B(-3.35, 3.35, .6, 1.65, -.2, .45, (150, 153, 161), name='Defensa')
        B(-3.35, -2.6, .6, 1.65, -1.3, -.2, (150, 153, 161), name='Defensa'); B(2.6, 3.35, .6, 1.65, -1.3, -.2, (150, 153, 161), name='Defensa')
        B(-.75, .75, .8, 1.35, 0.45, .53, (232, 233, 236), name='Placa')
        B(-3.25, 3.25, 1.65, 3.05, -1.7, 0, W, name='Frente')
        B(-3.25, 3.25, 2.55, 3.05, -4.3, -1.7, W, name='Salpicadera'); B(-2.35, 2.35, 1.35, 2.55, -4.3, -1.7, BLK, name='Motor')
        s.wedge(-3.25, 3.25, 3.05, 4.05, -3.9, 0, '-z', W, f=f, name='Cofre')
        B(-1.7, 1.7, 1.75, 2.85, 0, .09, (34, 37, 46), name='Parrilla')
        B(-1.6, 1.6, 2.25, 2.35, .09, .14, (90, 95, 106), name='Barra parrilla')
        for a in (-1.05, .55): B(a, a + .5, 2.42, 2.6, .09, .16, (225, 228, 235), 'Neon', name='Destello')
        for sg in (-1, 1):
            B(sg * 1.75, sg * 2.95, 2, 2.75, 0, .1, (250, 250, 244), 'Neon', name='Faro')
            B(sg * 2.97, sg * 3.25, 2, 2.75, 0, .1, (240, 140, 50), name='Direccional')
            B(sg * 3.25, sg * 3.31, 2, 2.75, -.6, 0, (240, 140, 50), name='Direccional')
        B(-3.25, 3.25, 1.35, 4.05, -7, -4.3, W, name='Puertas'); B(-3.25, 3.25, 3.05, 4.05, -4.3, -3.9, W, name='Tablero')
        # parabrisas inclinado con pilares
        s.wedge(-2.8, 2.8, 4.05, 6.15, -5.6, -4.02, '-z', GL, f=f, name='Parabrisas', refl=.12)
        for sg in (-1, 1): s.wedge(sg * 2.8, sg * 3.2, 4.05, 6.15, -5.6, -3.92, '-z', W, f=f, name='Pilar')
        B(-3.2, 3.2, 4.05, 6.15, -7, -5.6, W, name='Cabina'); B(-3.2, 3.2, 6.15, 6.5, -7, -5.35, W, name='Techo cabina')
        for sg in (-1, 1):
            B(sg * 3.2, sg * 3.26, 4.25, 5.85, -6.8, -5.55, GL, name='Ventanilla', refl=.12)
            s.wedge(sg * 3.2, sg * 3.255, 4.25, 5.85, -5.55, -4.35, '-z', GL, f=f, name='Ventanilla', refl=.12)
            B(sg * 3.25, sg * 3.32, 1.7, 4, -6.85, -6.78, (190, 193, 200), name='Junta'); B(sg * 3.25, sg * 3.36, 3.3, 3.5, -6.6, -6, BLK, name='Manija')
            B(sg * 3.2, sg * 3.55, 4.35, 4.55, -4.75, -4.6, BLK, name='Brazo espejo'); B(sg * 3.55, sg * 4.15, 4.1, 5.2, -4.85, -4.45, BLK, name='Espejo')
            s.beam((sg * 3.27, 2.2, -4.6), (sg * 3.27, 3.45, -6.95), .06, .7, RED, f=f, name='Franja')
        # caja trasera
        B(-3.5, 3.5, 1.35, 8.75, -16.8, -7, W, name='Caja'); B(-3.4, 3.4, 8.75, 8.95, -16.7, -7.1, (226, 228, 233), name='Techo caja')
        for sg in (-1, 1):
            q = sg * 3.5
            B(q, q + sg * .06, 3.1, 4.1, -16.8, -7, RED, name='Franja')
            B(q, q + sg * .06, 5.6, 6.3, -13.1, -10.9, RED, name='Cruz'); B(q, q + sg * .07, 4.85, 7.05, -12.35, -11.65, RED, name='Cruz')
            B(q, q + sg * .1, 7.75, 8.2, -16.4, -15.4, RED, 'Neon', name='Luz'); B(q, q + sg * .1, 7.75, 8.2, -8.4, -7.4, RED, 'Neon', name='Luz')
            wheel(s, f, sg * 2.9, -2.95, 1.15); wheel(s, f, sg * 3.05, -13.8, 1.15)
        B(-2.8, 2.8, 7.2, 8, -7, -6.7, BLK, name='Barra de luces')
        for i, c in enumerate(lights): B(-2.7 + i * 1.82, -2.7 + i * 1.82 + 1.76, 7.27, 7.93, -6.7, -6.55, c, name='Luz')
        for a, b in ((-3.2, -.05), (.05, 3.2)): B(a, b, 1.7, 7.4, -16.88, -16.8, (232, 234, 238), name='Puerta trasera'); B(a + .5, b - .5, 5, 6.6, -16.94, -16.88, GL, name='Ventana trasera')
        B(-3.4, 3.4, .6, 1.25, -17.3, -16.8, (110, 112, 120), name='Defensa trasera')
        # cruz sobre el cofre inclinado
        ang = math.degrees(math.atan2(1., 3.9)); g = f * Frame((0, 3.55, -1.95), rot(x=ang))
        s.box(-.95, .95, -.05, .05, -.32, .32, RED, f=g, name='Cruz'); s.box(-.32, .32, -.05, .06, -.95, .95, RED, f=g, name='Cruz')


def car(s, x, z, color, yaw=90):
    f = Frame((x, .2, z), rot(y=yaw)); B = lambda *a, **k: s.box(*a, f=f, **k); d = tuple(int(c * .82) for c in color)
    with s.group('Auto'):
        B(-2.6, 2.6, .7, 1.3, -6.2, 6.2, BLK, name='Chasis')
        for a, b in ((-7, -5.35), (-2.85, 2.95), (5.25, 6.9)): B(-2.9, 2.9, 1., 2.05, a, b, color, name='Carroceria')
        B(-2.9, 2.9, 2.05, 2.85, -7, 6.9, color, name='Carroceria')
        B(-2.75, 2.75, 2.85, 3.02, 3., 6.7, d, name='Cofre'); B(-2.75, 2.75, 2.85, 3.02, -6.8, -4.1, d, name='Cajuela')
        s.wedge(-2.3, 2.3, 2.85, 4.75, 1.2, 3.1, '-z', GL, f=f, name='Parabrisas', refl=.12); s.wedge(-2.3, 2.3, 2.85, 4.75, -4.1, -2.8, '+z', GL, f=f, name='Medallon', refl=.12)
        for sg in (-1, 1):
            s.wedge(sg * 2.3, sg * 2.55, 2.85, 4.75, 1.2, 3.2, '-z', color, f=f, name='Pilar'); s.wedge(sg * 2.3, sg * 2.55, 2.85, 4.75, -4.2, -2.8, '+z', color, f=f, name='Pilar')
            B(sg * 2.55, sg * 2.61, 3.05, 4.5, -.65, 1.1, GL, name='Ventanilla', refl=.12); B(sg * 2.55, sg * 2.61, 3.05, 4.5, -2.6, -.85, GL, name='Ventanilla', refl=.12)
            B(sg * 2.9, sg * 2.96, 1.1, 2.8, -.8, -.72, d, name='Junta'); B(sg * 2.9, sg * 3, 2.4, 2.55, -.4, .2, d, name='Manija')
            B(sg * 2.55, sg * 3.2, 3.05, 3.5, 1.5, 1.85, d, name='Espejo')
            wheel(s, f, sg * 2.6, 4.1, 1.05, .7); wheel(s, f, sg * 2.6, -4.1, 1.05, .7)
            B(sg * 1.6, sg * 2.75, 1.85, 2.5, 6.9, 6.98, (255, 232, 196), 'Neon', name='Faro'); B(sg * 1.7, sg * 2.75, 1.9, 2.5, -7.08, -7, RED, name='Calavera')
        B(-2.55, 2.55, 2.85, 4.75, -2.8, 1.2, color, name='Cabina'); B(-2.45, 2.45, 4.75, 4.9, -2.7, 1.1, color, name='Techo')
        B(-1.5, 1.5, 1.85, 2.5, 6.9, 6.97, (40, 44, 54), name='Parrilla')
        B(-2.95, 2.95, .85, 1.5, 6.9, 7.25, (120, 124, 134), name='Defensa'); B(-2.95, 2.95, .85, 1.5, -7.35, -7, (120, 124, 134), name='Defensa')
        B(-.7, .7, 1., 1.4, 7.25, 7.31, (232, 233, 236), name='Placa')


SKIN = (245, 205, 160); TAN = (196, 132, 88); PALE = (250, 224, 180)
SCRUB = (104, 152, 218); COAT = (242, 243, 246); NAVY = (34, 44, 74); INK = (28, 28, 34)


def person(s, name, x, z, face, shirt, pants, skin=SKIN, hair=(60, 38, 26), style='short', arms=(18, 18), swing=0, sleeve=.9,
           coat=None, y=.2, armswing=None, shoes=INK, tie=None, steth=False, belt=False, band=None, glasses=False, beard=False, gear=False):
    yaw = math.degrees(math.atan2(-face[0], -face[1])); f = Frame((x, y, z), rot(y=yaw)); asw = swing if armswing is None else armswing
    B = lambda *a, **k: s.box(*a, collide=False, **k)
    with s.group(name):
        for sg, sw in ((-1, swing), (1, -swing)):
            g = f * Frame((sg * .5, 2, 0), rot(x=sw))
            B(-.49, .49, -1.7, 0, -.49, .49, pants, f=g, name='Pierna'); B(-.5, .5, -2, -1.7, -.58, .5, shoes, f=g, name='Zapato')
        B(-1, 1, 2, 4, -.5, .5, coat or shirt, f=f, name='Torso')
        if coat:
            B(-.38, .38, 2.02, 3.98, -.55, -.5, shirt, f=f, name='Camisa')
            for a, b in ((-1.03, -.42), (.42, 1.03)): B(a, b, 1.15, 2.02, -.6, -.51, coat, f=f, name='Bata')
            B(-1.03, 1.03, 1.15, 2.02, .51, .6, coat, f=f, name='Bata')
            for sg in (-1, 1): B(sg * 1., sg * 1.08, 1.15, 2., -.51, .51, coat, f=f, name='Bata')
        if tie: B(-.13, .13, 2.5, 3.9, -.62, -.5, tie, f=f, name='Corbata')
        if steth:
            for sg in (-1, 1): s.beam((sg * .55, 4.0, -.6), (sg * .42, 3.1, -.6), .1, .1, (46, 50, 60), f=f, name='Estetoscopio', collide=False)
            s.beam((-.42, 3.1, -.61), (.42, 3.05, -.61), .1, .1, (46, 50, 60), f=f, name='Estetoscopio', collide=False)
            s.cyl((.42, 2.95, -.64), .15, .1, 'z', (190, 194, 202), 'Metal', f, name='Campana', collide=False)
        if belt: B(-1.03, 1.03, 2.02, 2.25, -.53, .53, (84, 62, 44), f=f, name='Cinturon')
        for sg, ang, sw in ((-1, arms[0], -asw), (1, arms[1], asw)):
            g = f * Frame((sg * 1.01, 3.5, 0), rot(z=sg * ang * .8) @ rot(x=sw)); c = sorted((0, sg * .98)); L = 2 * sleeve - .48
            if sleeve > .05: B(c[0], c[1], -L, .48, -.49, .49, coat or shirt, f=g, name='Manga')
            if sleeve < .99: B(c[0] + .02, c[1] - .02, -1.5, -L if sleeve > .05 else .48, -.47, .47, skin, f=g, name='Brazo')
            if band: B(c[0] - .02, c[1] + .02, -L + .1, -L + .4, -.52, .52, band, f=g, name='Brazalete')
        s.add((2, 1, 1), f * Frame((0, 4.5, 0)), skin, name='Head', collide=False, extra=dict(head=1))
        dome = lambda r, y, z, n: s.ball((0, y, z), r, hair, f=f, name=n, collide=False)
        if style in ('short', 'long', 'spiky'):
            dome(.76, 4.76, .16, 'Pelo'); B(-.44, .44, 4.92, 5.17, -.66, -.2, hair, f=f, name='Fleco')
            for sg in (-1, 1): B(sg * .5, sg * .71, 4.42, 4.98, -.3, .36, hair, f=f, name='Pelo')
        if style == 'long': B(-.58, .58, 3.35, 4.7, .42, .86, hair, f=f, name='Pelo largo')
        if style == 'spiky':
            for a, b, c in ((-.34, -.2, 20), (.32, -.1, -20), (0, .3, 10), (.05, -.42, -8)): s.add((.5, .5, .5), f * Frame((a, 5.26, b), rot(30, 40, c)), hair, name='Pelo', collide=False)
        if style == 'cap':
            dome(.72, 4.9, .06, 'Gorra'); s.cyl((0, 4.98, 0), .73, .26, 'y', hair, f=f, name='Gorra', collide=False); B(-.5, .5, 4.86, 4.98, -1.1, -.5, hair, f=f, name='Visera')
        if style == 'hardhat':
            dome(.76, 4.9, .02, 'Casco'); s.cyl((0, 4.93, -.04), .92, .12, 'y', hair, f=f, name='Casco', collide=False); B(-.12, .12, 4.95, 5.74, -.5, .55, hair, f=f, name='Casco')
        if glasses: B(-.5, .5, 4.52, 4.76, -.72, -.55, (190, 40, 40), f=f, name='Lentes')
        if beard: B(-.36, .36, 3.98, 4.2, -.68, -.4, hair, f=f, name='Barba')
        if gear: B(-1.5, -.7, 4.15, 4.7, .5, 1.3, (44, 48, 58), f=f, name='Camara'); s.cyl((-1.1, 4.42, 1.42), .22, .3, 'z', (24, 25, 30), f=f, name='Lente', collide=False)


def people(s):
    P = lambda *a, **k: person(s, *a, **k)
    BR = (92, 52, 32); BL = (240, 214, 120)
    with s.group('Personajes'):
        P('Peaton', -99, 48.3, (.5, 1), (44, 60, 92), INK, (190, 116, 74), (34, 30, 30), 'spiky', arms=(62, 62), sleeve=.0, swing=8)
        P('Doctor 1', -62.1, 49.6, (.55, 1), INK, INK, PALE, (128, 92, 58), arms=(48, 48), coat=COAT, steth=True, tie=(170, 36, 40), sleeve=.72, swing=6)
        P('Visitante rubio', -38.2, 51.8, (.6, 1), (44, 104, 184), INK, PALE, (236, 222, 160), arms=(50, 50), sleeve=.45, swing=14)
        P('Enfermera 1', -32.2, 50.7, (.7, -1), SCRUB, SCRUB, TAN, (112, 58, 38), 'long', arms=(24, 24), sleeve=.45, swing=24, shoes=W)
        P('Visitante 2', -25.1, 50.4, (.35, 1), (28, 32, 46), (72, 118, 190), PALE, BL, arms=(46, 46), sleeve=.6, swing=12, shoes=W)
        P('Medico con gorra', -37.6, 39.2, (.45, 1), (52, 74, 158), INK, PALE, (36, 46, 104), 'cap', arms=(30, 30), coat=COAT, steth=True, sleeve=.55, band=(52, 74, 158), swing=6)
        P('Doctora', -42.0, 31.5, (.5, -1), COAT, COAT, TAN, (62, 36, 28), 'long', arms=(12, 12), sleeve=.7, swing=22)
        P('Enfermera 2', -38.2, 33.4, (.8, -.7), SCRUB, NAVY, TAN, (66, 36, 28), 'long', arms=(26, 26), sleeve=.45, swing=24)
        P('Enfermero', -37.7, 27.5, (.6, -1), SCRUB, SCRUB, TAN, (82, 40, 28), arms=(26, 26), sleeve=.45, swing=30, shoes=W)
        P('Doctor 2', -45.6, 10.4, (.6, 1), COAT, COAT, TAN, (52, 34, 26), arms=(24, 24), tie=(160, 34, 40), y=.45, sleeve=.55, swing=8)
        P('Enfermero rubio', -38.3, 15.2, (-.3, -1), SCRUB, SCRUB, TAN, (240, 206, 92), arms=(28, 28), sleeve=.5, swing=22, shoes=(70, 100, 180))
        P('Doctor canoso', -36.6, 7.4, (.35, 1), (40, 58, 96), INK, TAN, (120, 116, 112), arms=(26, 26), coat=COAT, steth=True, beard=True, y=.45, sleeve=.85)
        P('Paramedico', -40.6, 5.2, (.6, 1), (40, 48, 66), (40, 48, 66), TAN, (58, 34, 26), arms=(12, 12), belt=True, y=.45, tie=(200, 204, 212), sleeve=.75)
        P('Trabajador', -29.0, 9.0, (.2, 1), (32, 52, 82), (30, 78, 110), TAN, (244, 186, 60), 'hardhat', arms=(14, 14), belt=True, glasses=True, y=.45, sleeve=.45, shoes=W)
        P('Camarografo', -16.7, 17.9, (.75, 1), (22, 32, 38), (24, 82, 86), SKIN, (146, 72, 32), 'spiky', arms=(26, 26), sleeve=.45, swing=30, shoes=W, gear=True)
        P('Paciente', -21.6, -3.2, (.2, 1), (236, 238, 242), (52, 88, 150), TAN, (40, 130, 78), arms=(8, 8), y=.5, sleeve=.6)
        P('Doctora interior', -20.5, -14.6, (.1, 1), COAT, COAT, TAN, (58, 36, 28), arms=(10, 10), y=8, sleeve=.8)
        P('Doctor interior', -30.2, -14.6, (0, 1), (70, 80, 100), INK, SKIN, (40, 34, 34), arms=(20, 20), y=8, coat=COAT)
        P('Visitante interior 1', -52.6, 24, (1, .3), COAT, (120, 150, 200), SKIN, (50, 40, 36), arms=(16, 16), y=.4)
        P('Visitante interior 2', -52.8, 21.2, (-.4, 1), (60, 90, 140), (52, 88, 150), TAN, (110, 60, 40), arms=(10, 10), y=.4, sleeve=.5)
        P('Recepcionista', -18.5, -20, (0, 1), SCRUB, SCRUB, SKIN, BR, 'long', arms=(8, 8), y=.5, sleeve=.5)
