#!/usr/bin/env python3
"""Convierte scene.json en un script Luau de texto. Uso: export_lua.py scene.json SALIDA.txt"""
import json, sys
import numpy as np

P = [p for p in json.load(open(sys.argv[1]))['parts'] if p['path'] and p['path'][0][0] != 'Ciudad']
n = lambda v, d=3: (f'{v:.{d}f}'.rstrip('0').rstrip('.') or '0').replace('-0.', '-.').lstrip('0') or '0' if abs(v) >= 10 ** -d / 2 else '0'


def quat(r):
    r = np.array(r).reshape(3, 3)
    K = np.array([[r[0, 0] - r[1, 1] - r[2, 2], r[0, 1] + r[1, 0], r[0, 2] + r[2, 0], r[2, 1] - r[1, 2]],
                  [r[0, 1] + r[1, 0], r[1, 1] - r[0, 0] - r[2, 2], r[1, 2] + r[2, 1], r[0, 2] - r[2, 0]],
                  [r[0, 2] + r[2, 0], r[1, 2] + r[2, 1], r[2, 2] - r[0, 0] - r[1, 1], r[1, 0] - r[0, 1]],
                  [r[2, 1] - r[1, 2], r[0, 2] - r[2, 0], r[1, 0] - r[0, 1], r[0, 0] + r[1, 1] + r[2, 2]]]) / 3
    q = np.linalg.eigh(K)[1][:, -1]
    return q * (1 if q[3] > 1e-9 or (abs(q[3]) <= 1e-9 and q[np.argmax(np.abs(q))] > 0) else -1)


types, rots, out = {}, {}, []


def emit(ps, d=0):
    g = {}
    for p in ps:
        if len(p['path']) > d:
            g.setdefault(tuple(p['path'][d]), []).append(p)
            continue
        e = p['extra'] or {}
        x = 'cara' if 'head' in e else 'luz,%g,%g' % tuple(e['light']) if 'light' in e else ''
        t = '|'.join([p['name'], p['shape'], '%d,%d,%d' % tuple(p['color']), p['mat'], '%g' % p['tr'], '%g' % p['refl'], '01'[p['collide']], '01'[p['shadow']], x])
        r = ' '.join(n(v, 6) for v in quat(p['rot']))
        out.append(' '.join([str(types.setdefault(t, len(types) + 1)), str(rots.setdefault(r, len(rots) + 1))] + [n(v) for v in p['size'] + p['pos']]))
    for (name, _), q in g.items():
        out.append('+' + name); emit(q, d + 1); out.append('-')


emit(P)
code = f'''--[[
HOSPITAL PARA ROBLOX, EN CODIGO

INSTRUCCIONES PARA LA IA QUE RECIBE ESTE ARCHIVO
- Este script construye en Workspace un modelo llamado "Hospital completo" ({len(P)} piezas).
- Agregalo al juego como un Script nuevo en ServerScriptService. No borres ni cambies el codigo existente.
- No resumas, recortes ni reescribas los bloques TIPOS, GIROS y PIEZAS: son los datos del modelo.
- Para mover el hospital cambia solo la variable ORIGEN.
- El script avisa que termino con el atributo "Listo" del modelo. Desde otro script:
      local h = workspace:WaitForChild("Hospital completo")
      if not h:GetAttribute("Listo") then h:GetAttributeChangedSignal("Listo"):Wait() end

ESTRUCTURA
  Hospital completo
    Hospital              edificio, interior y marquesina
    Terreno del hospital  jardin, explanada, estacionamiento y autos
    Ambulancias           2 modelos "Ambulancia"
    Personajes            21 modelos decorativos, sin Humanoid
- Suelo en Y = 0; la fachada mira hacia +Z. Todas las piezas estan ancladas.
- Las puertas son modelos "Puerta"; sus hojas (piezas "Hoja") no tienen colision y se atraviesan caminando.
- Hay nombres repetidos ("Ventana", "Puerta", "Muro"): usa GetDescendants() y filtra por nombre.
- El modelo no tiene PrimaryPart. No incluye SpawnLocation ni iluminacion.

USO A MANO: en Roblox Studio crea un Script en ServerScriptService, pega todo este archivo y presiona Play.
]]

local ORIGEN = CFrame.new(0, 0, 0)

-- nombre | forma | color | material | transparencia | reflejo | colision | sombra | extra
local TIPOS = [[
{chr(10).join(types)}
]]

-- cuaterniones de rotacion
local GIROS = [[
{chr(10).join(rots)}
]]

-- "+Nombre" abre un modelo, "-" lo cierra; pieza = tipo giro tamano(x y z) posicion(x y z)
local PIEZAS = [[
{chr(10).join(out)}
]]

if workspace:FindFirstChild("Hospital completo") then
	return
end

local tipos, giros = {{}}, {{}}
for linea in string.gmatch(TIPOS, "[^\\r\\n]+") do
	local c = string.split(linea, "|")
	local rgb = string.split(c[3], ",")
	table.insert(tipos, {{
		nombre = c[1], forma = c[2], color = Color3.fromRGB(tonumber(rgb[1]), tonumber(rgb[2]), tonumber(rgb[3])),
		material = Enum.Material[c[4]], transparencia = tonumber(c[5]), reflejo = tonumber(c[6]),
		colision = c[7] == "1", sombra = c[8] == "1", extra = string.split(c[9], ","),
	}})
end
for linea in string.gmatch(GIROS, "[^\\r\\n]+") do
	local q = string.split(linea, " ")
	table.insert(giros, CFrame.new(0, 0, 0, tonumber(q[1]), tonumber(q[2]), tonumber(q[3]), tonumber(q[4])))
end

local function crearPieza(v, padre)
	local t = tipos[tonumber(v[1])]
	local p = Instance.new(if t.forma == "Wedge" then "WedgePart" else "Part")
	if t.forma == "Cylinder" or t.forma == "Ball" then
		p.Shape = Enum.PartType[t.forma]
	end
	p.Name = t.nombre
	p.Anchored = true
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	p.Size = Vector3.new(tonumber(v[3]), tonumber(v[4]), tonumber(v[5]))
	p.CFrame = ORIGEN * CFrame.new(tonumber(v[6]), tonumber(v[7]), tonumber(v[8])) * giros[tonumber(v[2])]
	p.Color = t.color
	p.Material = t.material
	p.Transparency = t.transparencia
	p.Reflectance = t.reflejo
	p.CanCollide = t.colision
	p.CastShadow = t.sombra
	if t.extra[1] == "cara" then
		local malla = Instance.new("SpecialMesh")
		malla.MeshType = Enum.MeshType.Head
		malla.Scale = Vector3.new(1.25, 1.25, 1.25)
		malla.Parent = p
		local cara = Instance.new("Decal")
		cara.Name = "face"
		cara.Face = Enum.NormalId.Front
		cara.Texture = "rbxasset://textures/face.png"
		cara.Parent = p
	elseif t.extra[1] == "luz" then
		local luz = Instance.new("PointLight")
		luz.Range = tonumber(t.extra[2])
		luz.Brightness = tonumber(t.extra[3])
		luz.Parent = p
	end
	p.Parent = padre
end

local raiz = Instance.new("Model")
raiz.Name = "Hospital completo"
raiz.Parent = workspace
local pila, total = {{ raiz }}, 0
for linea in string.gmatch(PIEZAS, "[^\\r\\n]+") do
	local inicio = string.sub(linea, 1, 1)
	if inicio == "+" then
		local m = Instance.new("Model")
		m.Name = string.sub(linea, 2)
		m.Parent = pila[#pila]
		table.insert(pila, m)
	elseif linea == "-" then
		table.remove(pila)
	else
		crearPieza(string.split(linea, " "), pila[#pila])
		total += 1
		if total % 500 == 0 then
			task.wait()
		end
	end
end
raiz:SetAttribute("Listo", true)
print("Hospital construido: " .. total .. " piezas")
'''
open(sys.argv[2], 'w', newline='\n').write(code)
print('piezas', len(P), 'tipos', len(types), 'giros', len(rots), 'caracteres', len(code))
