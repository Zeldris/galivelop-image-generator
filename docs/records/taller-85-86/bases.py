"""P-9nygag: bases de la segunda tanda, desde q2277 (escena) y q2278 (banco). Todo sale de GVIG.
Uso, desde la raíz: ~/.cache/gvig-taller/venv/bin/python docs/records/taller-85-86/bases.py (necesita numpy y Pillow)."""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
D = Path.home() / ".local/share/gvig/projects/portal/orders/marca"
R = Path("examples/portal/referencias")
A = Image.open(D / "85-taller-conjunto/@portada/attempts/q2277.raw.png").convert("RGB")
B = Image.open(D / "86-banco-trabajo/@portada/attempts/q2278.raw.png").convert("RGB")
Z = lambda P: [(44 + x / 3, 350 + y / 3) for x, y in P]   # coordenadas medidas sobre un recorte ampliado x3
VERDE = (0, 255, 0)
FIG = {
 "voz": [(385,180),(385,120),(430,85),(490,82),(515,110),(505,205),(470,215),(480,280),(515,310),(515,440),(580,470),(585,540),(600,600),(598,690),(535,695),(540,810),(490,830),(480,935),(550,960),(550,985),(440,985),(482,1010),(478,1030),(362,1015),(355,840),(312,830),(330,770),(305,690),(345,610),(355,500),(385,490),(385,465),(330,465),(315,430),(330,290),(380,230),(425,215)],
 "pintura": [(768,205),(765,150),(800,122),(885,120),(892,140),(870,225),(845,235),(855,268),(925,275),(918,480),(960,510),(955,560),(975,620),(972,695),(905,695),(908,760),(895,810),(890,900),(943,925),(940,945),(835,948),(790,945),(750,948),(745,800),(735,770),(750,610),(665,580),(640,268),(715,255),(760,268),(800,230)],
 "musica": [(1118,215),(1125,160),(1160,138),(1225,150),(1220,240),(1190,250),(1195,280),(1230,310),(1232,440),(1300,480),(1315,560),(1315,665),(1262,668),(1258,715),(1235,735),(1222,870),(1270,890),(1268,908),(1165,900),(1190,920),(1188,935),(1095,922),(1095,800),(1075,770),(1060,720),(1090,480),(1060,440),(1055,340),(1085,290),(1150,250)],
 "imagen": [(1472,240),(1475,190),(1510,163),(1572,175),(1565,265),(1535,275),(1562,330),(1565,430),(1625,480),(1640,525),(1560,560),(1585,720),(1580,840),(1622,860),(1620,875),(1520,872),(1515,890),(1425,880),(1435,770),(1425,740),(1435,575),(1420,350),(1450,290),(1500,270)],
}
def poli(P, tam, crece=0):
    m = Image.new("L", tam, 0); ImageDraw.Draw(m).polygon(P, fill=255)
    return m.filter(ImageFilter.MaxFilter(2 * crece + 1)) if crece else m

# 1. Taller vacío: cada artesano se tapa, fila a fila, con lo que tiene a los lados
a = np.asarray(A).astype(float); m = np.zeros(a.shape[:2], bool)
for n, P in FIG.items(): m |= np.asarray(poli(Z(P), A.size, 9)) > 0
for x0, y0, x1, y1 in ((212, 505, 260, 590), (340, 520, 378, 590), (455, 520, 490, 590), (562, 520, 615, 592), (78, 285, 110, 330)): m[y0:y1, x0:x1] = True
rng = np.random.default_rng(1)
for y in range(a.shape[0]):
    xs = np.flatnonzero(m[y]); 
    for t in np.split(xs, np.flatnonzero(np.diff(xs) > 1) + 1) if len(xs) else []:
        i, d = a[y, t[0]-12:t[0]].mean(0), a[y, t[-1]+1:t[-1]+13].mean(0); k = np.linspace(0, 1, len(t))[:, None]
        a[y, t] = (i * (1 - k) + d * k) * rng.uniform(.75, 1.2, (len(t), 1))
V = Image.fromarray(a.clip(0, 255).astype("uint8")).crop((92, 46, 1294, 722)).resize((1344, 768), Image.LANCZOS)
V.save(R / "85-taller-encendido-base.png")

# 2. Artesanos: figura de la escena sobre verde, a 768x1152, todos con la misma altura
farol = A.crop((455, 505, 485, 592)).copy(); mf = poli([(8,20),(10,2),(20,0),(27,10),(29,30),(30,60),(28,78),(4,80),(2,60),(3,35)], farol.size)
for n, P in FIG.items():
    F = Image.new("RGB", A.size, VERDE); q = Z(P); F.paste(A, (0, 0), poli(q, A.size))
    ys = [y for _, y in q]; xs = [x for x, _ in q]; h = max(ys) - min(ys); e = 1010 / h
    cx = (min(xs) + max(xs)) / 2 - (30 if n in ("musica", "imagen") else 0) / 3 * 1.5; w, H = 768 / e, 1152 / e; y0 = min(ys) - 80 / e
    G = F.transform((768, 1152), Image.EXTENT, (cx - w/2, y0, cx + w/2, y0 + H), Image.BICUBIC)
    g = ImageDraw.Draw(G); T = lambda x, y: ((44 + x/3 - cx + w/2) * e, (350 + y/3 - y0) * e)
    fig = G.copy(); mk = Image.new("L", G.size, 0); mk.paste(255, (0, 0), poli([T(*p) for p in P], G.size))
    if n == "musica":   # laúd a la espalda, detrás del cuerpo
        L = Image.new("RGB", G.size, VERDE); l = ImageDraw.Draw(L); c = T(1050, 480)
        l.line([T(1050, 480), T(1062, 185)], fill=(120, 86, 30), width=26); l.line([T(1062, 185), T(1030, 165)], fill=(90, 62, 22), width=28)
        l.ellipse((c[0]-100, c[1]-60, c[0]+100, c[1]+210), fill=(184, 134, 43), outline=(13, 23, 30), width=6)
        l.ellipse((c[0]-62, c[1]+30, c[0]-2, c[1]+90), fill=(13, 23, 30)); L.paste(fig, (0, 0), mk); G = L
    if n == "imagen":   # linterna mágica a la espalda y el farol de la figura anterior en la mano
        L = Image.new("RGB", G.size, VERDE); l = ImageDraw.Draw(L); x, y = T(1395, 330)
        l.rectangle((x-90, y, x+110, y+300), fill=(110, 78, 28), outline=(13, 23, 30), width=6)
        l.rectangle((x-10, y-90, x+40, y), fill=(60, 66, 74), outline=(13, 23, 30), width=5); l.polygon([(x-25, y-90), (x+55, y-90), (x+15, y-125)], fill=(60, 66, 74))
        l.rectangle((x-165, y+95, x-90, y+185), fill=(184, 134, 43), outline=(13, 23, 30), width=5); l.ellipse((x-185, y+85, x-145, y+195), fill=(220, 180, 90), outline=(13, 23, 30), width=5)
        L.paste(fig, (0, 0), mk); f = farol.resize((int(30*e*1.05), int(87*e*1.05)), Image.BICUBIC); u, v = T(1628, 495)
        L.paste(f, (int(u - f.width*.5), int(v)), mf.resize(f.size)); G = L
    G.save(R / ("85-artesano-%s-base.png" % n)); print(n, "escala", round(e, 3), "pies en", [round(c) for c in ((min(xs)+max(xs))/2, max(ys))], "alto en escena", round(h))

# 3. Banco: la lámina enderezada, y su fondo pasado a madera oscura
def coef(o, d):
    M = []; 
    for (x, y), (u, v) in zip(o, d): M += [[x, y, 1, 0, 0, 0, -u*x, -u*y], [0, 0, 0, x, y, 1, -v*x, -v*y]]
    return np.linalg.solve(np.array(M, float), np.array(d, float).ravel())
S = B.transform((1344, 768), Image.PERSPECTIVE, coef([(0,0),(1344,0),(1344,768),(0,768)], [(118,46),(1206,44),(1268,708),(66,716)]), Image.BICUBIC)
s = np.asarray(S).astype(float); az = np.clip((s[..., 2] - s[..., 0] - 5) / 25, 0, 1)[..., None]; y, x = np.mgrid[0:768, 0:1344]
L = s.mean(2, keepdims=True); junta = (np.abs(((y + 20) % 192) - 96) > 94)[..., None]
mad = np.array([58, 42, 24.]) * (.55 + L / 110) * (1 + .12 * np.sin(y / 3.1 + 2.5 * np.sin(x / 160) + y // 192))[..., None]; mad = np.where(junta, 10, mad)
placa = np.zeros((768, 1344, 1)); placa[395:600, 960:1230] = 1
s = s * (1 - az * (1 - placa)) + mad * az * (1 - placa)
Image.fromarray(s.clip(0, 255).astype("uint8")).save(R / "86-banco-trabajo-base.png")
