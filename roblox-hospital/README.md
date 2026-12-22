# Hospital para Roblox Studio

- `Mapa_Hospital.rbxl`: mapa completo (hospital, ciudad, iluminacion y camara). Abrir con doble clic en Roblox Studio.
- `Hospital_Modelo.rbxm`: hospital con su manzana, ambulancias y personajes, para insertarlo en otro juego
  (clic derecho en Workspace > Insert from File).
- `Hospital_Codigo.txt`: el mismo hospital como script Luau de texto, para pegarlo en un Script o darselo a otra IA.

Todo son piezas nativas ancladas, sin scripts ni recursos externos de terceros.

## Regenerar

    pip install numpy fonttools mapbox_earcut
    python3 build.py SALIDA      # crea los .rbxlx / .rbxmx y scene.json
    python3 check.py SALIDA/scene.json   # detecta caras superpuestas y piezas duplicadas
    python3 export_lua.py SALIDA/scene.json Hospital_Codigo.txt   # version en texto

`kit.py` piezas basicas y exportador, `hospital.py` edificio, `city.py` calles y entorno, `vehicles.py` vehiculos y personajes.
La fuente del letrero (Carlito Bold) se configura en `build.py`.
