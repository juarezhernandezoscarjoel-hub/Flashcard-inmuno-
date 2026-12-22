#!/usr/bin/env python3
"""Genera los .rbxlx / .rbxmx del hospital. Uso: python3 build.py CARPETA_SALIDA [camara.json]"""
import json, sys
import numpy as np
import kit, hospital, city, vehicles

FONT = '/usr/share/fonts/truetype/crosextra/Carlito-Bold.ttf'
out = sys.argv[1]
s = kit.Scene()
city.build(s)
nc = len(s.parts)
hospital.build(s, FONT)
city.hospital_grounds(s)
with s.group('Ambulancias'):
    vehicles.ambulance(s, 7.75, -6.4); vehicles.ambulance(s, 18.4, -6.2, (vehicles.RED, (120, 132, 152), vehicles.RED))
vehicles.people(s)
sp = s.add((8, .1, 8), kit.Frame((-34, .26, 22)), (255, 255, 255), name='Inicio', tr=1, collide=False, shadow=False, extra=dict(spawn=1))

# camara del punto de vista de la imagen de referencia
CAM = dict(pos=[23.64, 39.47, 86.64], yaw=.53, pitch=-.41, fov=52.13)
if len(sys.argv) > 2:
    v = json.load(open(sys.argv[2])); CAM = dict(pos=v[:3], yaw=v[3], pitch=v[4], fov=float(np.degrees(2 * np.arctan(477.5 / v[6]))))
R = kit.rot(x=np.degrees(CAM['pitch']), y=np.degrees(CAM['yaw']))


def cf(name, p, r):
    v = zip(['X', 'Y', 'Z', 'R00', 'R01', 'R02', 'R10', 'R11', 'R12', 'R20', 'R21', 'R22'], list(p) + list(r.ravel()))
    return f'<CoordinateFrame name="{name}">' + ''.join(f'<{k}>{x:.6g}</{k}>' for k, x in v) + '</CoordinateFrame>'


def num(t, **k): return ''.join(f'<{t} name="{a}">{b}</{t}>' for a, b in k.items())
def c3(name, *c): return f'<Color3 name="{name}">' + ''.join(f'<{k}>{v / 255:.4f}</{k}>' for k, v in zip('RGB', c)) + '</Color3>'


w = kit.Writer()
def ws():
    w.item('Camera', '<string name="Name">Camera</string>' + cf('CFrame', CAM['pos'], R) + num('float', FieldOfView=round(CAM['fov'], 2)), ref='CAM')
    w.item('Model', '<string name="Name">Mapa Hospital</string>', lambda: w.tree(s.parts))
w.item('Workspace', '<string name="Name">Workspace</string><Ref name="CurrentCamera">CAM</Ref><bool name="StreamingEnabled">false</bool>', ws)
def lt():
    w.item('Sky', '<string name="Name">Cielo</string>' + num('int', StarCount=3000))
    w.item('Atmosphere', '<string name="Name">Atmosfera</string>' + num('float', Density=.24, Offset=.1, Glare=0, Haze=1.2) + c3('Color', 200, 218, 230) + c3('Decay', 150, 175, 195))
    w.item('ColorCorrectionEffect', '<string name="Name">Color</string>' + num('float', Brightness=.01, Contrast=.06, Saturation=.04) + '<bool name="Enabled">true</bool>')
    w.item('BloomEffect', '<string name="Name">Brillo</string>' + num('float', Intensity=.25, Size=18, Threshold=1.6) + '<bool name="Enabled">true</bool>')
w.item('Lighting', '<string name="Name">Lighting</string><string name="TimeOfDay">14:36:00</string><bool name="GlobalShadows">true</bool><token name="Technology">4</token>'
       + num('float', Brightness=2.6, GeographicLatitude=62, EnvironmentDiffuseScale=.7, EnvironmentSpecularScale=.6, ShadowSoftness=.15, ExposureCompensation=.05)
       + c3('Ambient', 88, 92, 104) + c3('OutdoorAmbient', 128, 134, 148), lt)
w.save(out + '/Mapa_Hospital.rbxlx')
m = kit.Writer(); m.item('Model', '<string name="Name">Hospital completo</string>', lambda: m.tree([p for p in s.parts[nc:-1]])); m.save(out + '/Hospital_Modelo.rbxmx')
json.dump(dict(cam=CAM, parts=[{**p, 'pos': [round(float(a), 5) for a in p['pos']], 'rot': [round(float(a), 7) for a in p['rot'].ravel()], 'head': bool(p['extra'] and 'head' in p['extra'])} for p in s.parts]), open(out + '/scene.json', 'w'))
print('piezas:', len(s.parts), ' solo hospital:', len(s.parts) - nc)
