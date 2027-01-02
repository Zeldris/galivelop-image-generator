"""P-hrfeqw: pinta la C3 aprobada (ficha maktor-terreno) por piezas, cada una en grande y en una sola pasada.
Uso: terreno_pinta.py CARPETA_C3 cie2 | lln1 … lln5 | hor1 … hor3 | loc1 loc2 | SALIDA.png (montaje)      → init en examples/tarkor/entrega/referencias y pedido en ~/.cache/gvt/gorhorn2
El llano va en cinco ventanas de 672x384 sin cielo que se solapan 168 px, pintadas al doble y a 0,36. En tres de 1000x571 y a 0,50 (llc1)
el modelo rehacía la escena: borró caídos y troncos, y «ruts» y «drag marks» dieron rodadas de coche.
La loma, en dos de 1440x823 que se solapan 192 px. Todo sale de la C3c, que pasa docs/metodo/coherencia.py; el llano, de su suelo limpio (C3c-limpio).
Tapar armas y caídos con tierra copiada dejaba cortes rectos que el modelo pintaba como rocas; por eso ahora Blender pinta el suelo sin ellos."""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter
import monta_terreno as mt, terreno3d as t3
W, H = 2688, 1536; G = Path.home() / ".cache/gvt/gorhorn2"; R = Path(__file__).resolve().parents[3] / "examples/tarkor/entrega/referencias"
f32 = lambda i: np.asarray(i, np.float32)
LLANO = {f"lln{i + 1}": (504 * i, 815) for i in range(5)}; VW, VH = 672, 384
HORI = {f"hor{i + 1}": (844 * i, 440) for i in range(3)}; HW, HH = 1000, 571       # mesetas y horizonte: vale lo de encima del llano, sin el cielo
LOMA = {"loc1": (0, 713), "loc2": (1248, 713)}
CINE = ("Live-action film still from a dark fantasy epic, real location, natural textures, high contrast. Dusk in a red desert: the last low sun is far behind and to the left, "
        "raking warm light along the edges of the ground, long deep shadows falling to the right and towards the camera. Muted colours: dark umber, ochre, dried-blood red earth, cold blue grey sky. ")
P = {
 "cie2": (9402, None, CINE + "Only sky, filling the whole picture: a heavy dusk sky over a flat desert, large torn banks of dark slate blue storm cloud stretched by the wind from left to right in several "
   "layers, thick and weighty in the upper right, thinner and broken towards the lower left, where a pale dull gold glow comes from below the picture and lights the undersides of the clouds with faint ember "
   "orange. Real soft volume inside the clouds, smooth clean gradients between them. No sun, no moon, no stars, no birds, no smoke, no lightning, no rain, no land, no text."),
 "llano": (9431, .36, CINE + "Looking slightly down across a real eroded red earth slope after an ancient battle, no sky in the picture. Hard dry cracked ground with crumbling irregular edges, low broken earth ledges, "
   "gritty trampled soil, pebbles, loose stones, dust, small dry scrub tufts, patches of paler trodden earth. Sharpened rough wooden logs, black and charred, standing crooked or fallen. "
   "Old dark dried red stains soaked deep into the earth with uneven faded edges. Only earth, stone, dry scrub and burnt wood. "
   "No roads, no wheel tracks, no machines, no metal, no cloth, no bright objects, no rubbish, no poles, no houses, no standing people, no animals, no fire, no text."),
 "hori": (9451, .38, CINE + "Distant view over a wide eroded red desert valley at dusk: far flat-topped mesas and buttes of layered rock in the haze on the horizon, lower broken terraces and dry gullies in front of them, "
   "crumbling cliffs, scree, scattered boulders, sparse dry scrub. Each farther ridge paler, bluer and softer in the dusty air. Heavy dark slate blue clouds above. Only rock, earth and sky. "
   "No roads, no buildings, no people, no animals, no poles, no fire, no smoke, no text."),
 "loc1": (9421, .40, CINE + "Low camera close to hard cracked red earth on a bare rise, trodden by a battle: dry polygonal mud plates with crumbling edges, irregular cracks of different widths, dust, grit, small stones, broad bare "
   "footprints pressed into the crust, a few tufts of dry scrub. On the left a broken curved tower shield of dull grey metal half buried in the earth, scratched and dented. Right of it a heavy dark war mace lying on the ground: round head of "
   "pitted cracked brown stone with dried blood in the cracks, thick uneven black iron spikes, a riveted iron collar, a dark wooden shaft wrapped in worn leather. Far behind, out of focus, an eroded red plain. No people, no buildings, no fire, no text."),
 "loc2": (9421, .40, CINE + "Low camera close to hard cracked red earth on a bare rise, trodden by a battle: dry polygonal mud plates with crumbling edges, irregular cracks of different widths, dust, grit, small stones, shallow "
   "soft hollows pressed into the crust, tufts of dry scrub on the right. On the right a single wooden spear with a dirty bone point lies flat on the ground, half sunk in dust, its shadow touching it along its whole length. "
   "Far behind, out of focus, eroded red earth terraces. No people, no buildings, no fire, no text."),
}
def cielo2():       # cie2: la franja de encima de su horizonte, sin estirarla; menos verde arriba a la derecha
    import glob
    N = Image.open(sorted(glob.glob(mt.mp.V + "cie2/@panorama/attempts/q*.raw.png"))[-1]).convert("RGB"); N = f32(N.crop((0, 100, N.width, 556)).resize((W, 820), Image.LANCZOS))
    l = (N @ [.3, .59, .11])[..., None]; N = N * .72 + l * [.27, .28, .30]; return np.concatenate([N, np.repeat(N[-1:], H - 820, 0)])
def alfa(d, v, n): a = f32(Image.open(d / f"{v}-m-{n}.png").convert("RGBA").getchannel("A")); return a / max(a.max(), 1)
# loc1 y loc2 pintaron suelas modernas («footprints»): centro, medios ejes del interior (sin el borde) y giro en grados
SUELAS = [(718, 1311, 40, 25, -14), (602, 1377, 50, 21, 14), (738, 1436, 55, 29, -14), (918, 1283, 48, 15, -14), (1943, 1432, 55, 27, 36),
          (2301, 1161, 32, 8, 14), (2300, 1206, 38, 12, 20), (2306, 1257, 40, 11, 14), (2580, 1366, 56, 12, 22), (30, 1284, 40, 14, -10)]
GRANO = (1085, 1335)       # centro de un trozo de tierra limpia
def alisa(M):       # deja el hueco y el borde de cada huella y le quita el dibujo de la suela: su luz en bajo, con el grano de la tierra limpia
    M = M.copy(); S = M.copy()
    for x, y, a, b, g in SUELAS:
        r = a + 30; x0, x1, y0, y1 = max(x - r, 0), min(x + r, W), y - r, min(y + r, H); z = (slice(y0, y1), slice(x0, x1)); Y, X = np.mgrid[y0:y1, x0:x1].astype(np.float32); c, e = np.cos(np.radians(g)), np.sin(np.radians(g))
        q = np.hypot(((X - x) * c + (Y - y) * e) / a, ((Y - y) * c - (X - x) * e) / b); m = (q < 1.05).astype(np.float32)[..., None]; k = np.clip((1.12 - q) / .24, 0, 1)[..., None]
        C = S[z]; suave = mt.bl(C * m, 5) / np.maximum(mt.bl(m.repeat(3, 2) * 255, 5) / 255, .02)       # solo con luz de dentro: el borde no se corre
        t = S[GRANO[1] + y0 - y:GRANO[1] + y1 - y, GRANO[0] + x0 - x:GRANO[0] + x1 - x]; M[z] = M[z] * (1 - k) + k * suave * np.clip(t / np.maximum(mt.bl(t, 5), 1), .7, 1.35)
    return M
def edificios(ter):       # los postes de las atalayas siguen bajo sus zapatas: lo que queda por debajo del suelo se quita, que parecía un resto suelto
    a = f32(Image.open(ter + "-edificios.png").convert("RGBA"))
    for e in json.load(open(ter + "-sitios.json"))["edificios"]:
        if e["edificio"] != "atalaya": continue
        x, y, q = round(e["x"]), round(e["y"]), round(5 * e["px_m"]); a[y:y + q, max(x - q, 0):x + q, 3] *= np.clip((e["y"] + 4 - np.arange(y, y + q)) / 2, 0, 1)[:, None]
    return a
def sin_trama(I, y):       # Z-Image dejó un rayado en diagonal en el llano del fondo: se quita solo esa dirección (5 a 50 grados, de 3 a 11 px); la mediana lo emborronaba todo
    a = f32(I); h, w = a.shape[:2]; e = np.pad(a, ((h, 0), (w, 0), (0, 0)), "symmetric"); fy, fx = np.fft.fftfreq(2 * h)[:, None], np.fft.fftfreq(2 * w)[None]; r = np.hypot(fy, fx); g = np.degrees(np.arctan2(fy, fx)) % 180
    q = np.clip((r - .075) / .03, 0, 1) * np.clip((58 - g) / 10, 0, 1) * np.clip((g + 2) / 6, 0, 1); b = np.fft.ifft2(np.fft.fft2(e, axes=(0, 1)) * (1 - .9 * q)[..., None], axes=(0, 1)).real[h:, w:].clip(0, 255)
    k = np.clip((np.arange(h) + y - 752) / 10, 0, 1)[:, None, None]; return (a * (1 - k) + b * k).astype(np.float32)
def monta(d, v="C3c"):       # lo pintado en su sitio, con las máscaras de la maqueta; lo que aún no está pintado se ve en maqueta
    import glob
    A = f32(base(d, v, False)); loma, R0 = alfa(d, v, "loma"), alfa(d, v, "restos"); cerca = R0 * (np.arange(H)[:, None] > 1000); M = A.copy()       # las armas de delante ya van pintadas en loc1 y loc2
    loma = np.maximum(loma, mt.bl(f32(Image.fromarray((cerca > .05).astype(np.uint8) * 255).filter(ImageFilter.MaxFilter(35))), 8) / 255); k = np.clip(alfa(d, v, "caidos") + R0 - cerca, 0, 1)
    cielo = f32(Image.open(d / f"{v}.png").convert("RGBA").getchannel("A")) / 255; lejos = cielo * np.clip((835 - np.arange(H, dtype=np.float32)) / 20, 0, 1)[:, None]; lejos = np.clip(mt.bl(f32(Image.fromarray((lejos * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(13))), 2) / 255, 0, 1)       # 6 px más allá del filo: si no, el de la maqueta asoma como una línea
    for n, (x, y), w, h, z in [(n, p, HW, HH, lejos) for n, p in HORI.items()] + [(n, p, VW, VH, 1 - loma) for n, p in LLANO.items()] + [(n, p, 1440, 823, loma) for n, p in LOMA.items()]:
        f = sorted(glob.glob(mt.mp.V + f"{n}/@panorama/attempts/q*.raw.png")) + sorted(glob.glob(mt.mp.V + f"{n}b/@panorama/attempts/q*.raw.png")); h = min(h, H - y)       # «b»: repetida sobre el suelo limpio
        if not f: continue
        I = Image.open(f[-1]).convert("RGB").resize((w, {VW: VH, HW: HH}.get(w, 823)), Image.LANCZOS).crop((0, 0, w, h)); g = np.ones((h, w), np.float32); u = np.arange(w, dtype=np.float32); e = 160 if w < 1440 else 185
        if x: g *= np.clip(u / e, 0, 1)
        if w == VW: g *= np.clip(np.arange(h, dtype=np.float32) / 12, 0, 1)[:, None]
        g = (g * z[y:y + h, x:x + w])[..., None]; M[y:y + h, x:x + w] = M[y:y + h, x:x + w] * (1 - g) + (sin_trama(I, y) if n in HORI else f32(I)) * g
    M = alisa(M); azul = np.clip(M[..., 2] - .72 * M[..., 0], 0, None) * (1 - loma) * (1 - np.clip((825 - np.arange(H)) / 12, 0, 1)[:, None]); M[..., 2] -= azul; M[..., 1] -= .35 * azul; M[..., 0] += .25 * azul       # sangre azulada en el llano: a tierra
    k = (k * (1 - loma))[..., None]; M = M * (1 - k) + A * k; I = Image.fromarray(M.clip(0, 255).astype(np.uint8)).convert("RGBA"); I.alpha_composite(Image.fromarray(edificios(str(d / v)).astype(np.uint8))); return I.convert("RGB")
def sin_pozos(c, d, v, tope=3):       # el bloque que da la sombra de cada edificio no se ve, pero deja sin luz el suelo que encierra: parecía un pozo bajo las puertas. Ahí va la tierra de alrededor
    c = c.copy()
    for e in json.load(open(d / f"{v}-sitios.json"))["edificios"]:
        a = max(t3.RADIO[e["edificio"]], 3) * 1.25 * t3.F / e["distancia"]; b = max(a * (t3.OJO - e["suelo"]) / e["distancia"], 3) + 6; X, Y = e["x"], e["y"]
        x0, x1, y0, y1 = (int(np.clip(k, 0, l)) for k, l in ((X - a - 30, W), (X + a + 30, W), (Y - b - 30, H), (Y + b + 30, H))); z = c[y0:y1, x0:x1]; y, x = np.mgrid[y0:y1, x0:x1]
        m = (((x - X) / a) ** 2 + ((y - Y) / b) ** 2 < 1) & (z.max(-1) < (15 if e["edificio"] == "tienda" else tope)); l = np.stack([np.convolve(f, np.ones(9), "same") for f in m.astype(float)]) >= 8; m &= np.asarray(Image.fromarray((l * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(9))) > 0       # solo tiras de 8 px o más
        m = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5))) > 0
        if not m.any(): continue
        n = z.copy()
        for i in np.nonzero(m.any(0))[0]:
            q = np.nonzero(m[:, i])[0]
            for t in np.split(q, np.nonzero(np.diff(q) > 1)[0] + 1): u, w = z[max(t[0] - 1, 0), i], z[min(t[-1] + 1, len(z) - 1), i]; k = ((t - t[0] + 1) / (len(t) + 1))[:, None]; n[t, i] = u * (1 - k) + w * k
        f = mt.bl(m * 255., 1.5)[..., None] / 255; s = np.stack([mt.bl(n[..., j], 3) for j in range(3)], -1); g = np.random.default_rng(5).normal(size=m.shape); g = mt.bl((g * 30 + 128).clip(0, 255), 1.5) - 128; c[y0:y1, x0:x1] = n * (1 - f) + (s * (1 + g[..., None] / 220)) * f
    return c
def base(d, v="C3c", limpio=True):       # la maqueta sin edificios, sobre el cielo; limpio: sin armas ni caídos, que salían como maderos y se montan después; la sangre, a rojo oscuro; la tierra pisada, menos blanca
    a = f32(Image.open(d / f"{v}{'-limpio' * limpio}.png")); m = lambda n: f32(Image.open(d / f"{v}-m-{n}.png"))[..., None]; s, p = m("sangre"), m("senderos"); s, p = s / max(s.max(), 1), p / max(p.max(), 1); p = p * (1 - f32(Image.open(d / f"{v}-m-loma.png").convert("RGBA").getchannel("A"))[..., None] / 255)
    rng = np.random.default_rng(7); q = 0     # la sangre, absorbida a manchas: bordes rotos y huecos de tierra, no una cinta
    for r, k in ((2, .3), (7, .4), (20, .3)):
        z = f32(Image.fromarray(rng.integers(0, 256, (H // 2, W), np.uint8)).resize((W, H)).filter(ImageFilter.GaussianBlur(r))); q = q + k * (z - z.mean()) / z.std()
    s = f32(Image.fromarray((s[..., 0] * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(4)))[..., None] / 255; s = np.clip((s - .42 + .30 * q[..., None]) * 2.2, 0, 1) * (s > .04)
    c = sin_pozos(a[..., :3], d, v); l = c @ [.3, .59, .11]; l = l[..., None]; c = c * (1 - .55 * p) + .55 * p * l * [1.22, .93, .68]; c = c * (1 - .8 * s) + .8 * s * (l * [.62, .10, .07] + [20, 2, 2])
    t = a[..., 3:] / 255; return Image.fromarray(np.clip(c * t + np.clip(mt.bl(cielo2(), 2), 0, 255) * (1 - t), 0, 255).astype(np.uint8))
if __name__ == "__main__":
    d = Path(sys.argv[1]).expanduser(); B = {}
    for k in sys.argv[2:]:
        if k.endswith('.png'): monta(d).save(k); continue
        s, f, t = P.get(k) or P["hori" if k in HORI else "llano"]; o = {"profile": "panorama", "prompt": t, "params": {"steps": 12}, "key": f"video/{k}", "seed": s, "count": 1}
        if f:
            (x, y), w, h = (LOMA[k], 1440, 823) if k in LOMA else (HORI[k], HW, HH) if k in HORI else (LLANO[k], VW, VH); v = k not in LOMA; B[v] = B.get(v) or base(d, limpio=v)
            B[v].crop((x, y, x + w, y + h)).resize((1344, 768), Image.LANCZOS).save(R / f"init-{k}.png"); o |= {"initImage": f"entrega/referencias/init-{k}.png", "strength": f}
        (G / f"{k}.json").write_text(json.dumps(o, ensure_ascii=False)); print(k, "listo")
