# entrega.py : escribe en la carpeta del Origen el PNG, el WebP de 1600 px y la ficha de la ilustracion 3 (P-dm34gg)
import json,os,subprocess as sp,hashlib
R=os.path.dirname(os.path.abspath(__file__)); D=os.path.expanduser('~/Desktop/images-social/galivelop/Tarkor/2027-01/'); S=os.path.expanduser('~/.cache/gvt/gorhorn/gorhorn-t43-final.png'); N='tarkor-3-gorhorn-hoy'
assert not os.path.exists(D+N+'.png'), 'ya existe'
sp.run(['ffmpeg','-v','error','-i',S,'-map_metadata','-1',D+N+'.png'],check=True)
sp.run(['ffmpeg','-v','error','-i',S,'-vf','scale=1600:-2:flags=lanczos','-c:v','libwebp','-quality','90',D+N+'.webp'],check=True)
L=json.load(open(R+'/pedidos.json')); L.sort(key=lambda e:e['encargo'])
o=[f'# {N} — Gorhorn hoy (P-dm34gg, ilustración 3)','','- **Archivos:** `'+N+'.png` (2688×1536) y `'+N+'.webp` (1600 px de ancho).','- **Modelo:** Z-Image Turbo (`z_image_turbo-Q6_K.gguf`), con GVIG, en local, 8 pasos, 1344×768 por pieza.','- **Licencia:** Apache 2.0; permite publicar.','- **Cómo está hecha:** el orco sale solo de texto y sus zonas se rehicieron de cerca; la cuenca parte de una maqueta 3D propia. Las piezas se montaron y se fundieron. No lleva recortes de otras imágenes.','- **Aprobada** por la persona el 2026-12-26 (7-8 sobre 10), por debajo del listón de 9 y aceptada así.','','## Piezas, semillas y textos','']
for e in L: o+=[f"### {e['para']} (#{e['encargo']})",'',f"Semilla {e['seed']}"+(f", sobre una imagen propia a fuerza {e['strength']}" if e.get('strength') else ', solo con texto')+'.','',e['prompt'],'']
open(D+N+'.md','w').write('\n'.join(o))
for x in('.png','.webp','.md'):
    b=open(D+N+x,'rb').read(); print(N+x,len(b),hashlib.sha256(b).hexdigest()[:12])
