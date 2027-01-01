"""P-hrfeqw: escribe la escena de la maqueta para docs/metodo/coherencia.py: cada arma, tronco y edificio, con el suelo que tiene debajo.
Uso: escena.py SALIDA.json   (borrador en 15 s). Blender escribe la exacta al pintar la maqueta."""
import json, sys
import numpy as np
import terreno3d as t3
px = lambda p: [round(float(t3.W / 2 + t3.F * p[0] / p[1]), 1), round(float(t3.HZ + t3.F * (t3.OJO - p[2]) / p[1]), 1)]
def pieza(nombre, V, z, **k):
    """Hasta 40 puntos: las dos puntas, el más bajo y el resto repartidos."""
    s = z(V[:, 0], V[:, 1]); c = V - V.mean(0); eje = np.linalg.svd(c, full_matrices=False)[2][0]; t = c @ eje; i = np.unique(np.r_[t.argmin(), t.argmax(), (V[:, 2] - s).argmin(), np.linspace(0, len(V) - 1, 37).astype(int)])
    u, v = np.array([px(p) for p in V]).T; d = dict(name=nombre, points=[[round(float(q), 3) for q in (*V[j], s[j])] for j in i], box=[float(q) for q in (u.min(), v.min(), u.max(), v.max())])
    if k.pop("recta", 0) and np.ptp(t) > .6: d["line"] = [[round(float(q), 1) for q in p] for p in t3.puntas(V)]
    return d | k
def escena(X, Y, Z):
    z = lambda x, d: t3.zs(X, Y, Z, x, d); P, D = [], []
    r = t3.restos(np.random.default_rng(11), z); P += [pieza(n, v, z, recta=1) for n, v in zip(r.N, r.V)]
    for g, n, x, d, e in t3.SITIOS:
        mx, md = t3.m(x, d); R = t3.RADIO[n]; s = float(z(mx, md)); a = np.linspace(0, 2 * np.pi, 8, False); q = np.c_[mx + R * .8 * np.cos(a), md + R * .8 * np.sin(a)]; w = R * .28 * t3.F / d; y = px((mx, md, s))[1]; nom = f"{n} {x}"
        P.append(dict(name=nom, points=[[round(float(v), 3) for v in (mx, md, s, s)]], feet=[[round(float(v), 3) for v in (*p, s, z(*p))] for p in q]))
        if n in ("choza", "tienda", "salon"): D.append(dict(name=nom, box=[x - w, y - 2.2 * t3.F / d, x + w, y], distance=d))
    return dict(pieces=P, doors=D)
def escribe(f, *G): E = escena(*G); json.dump(E, open(f, "w"), ensure_ascii=False); print(len(E["pieces"]), "piezas en", f)
def alto(X, Y, Z, x, d):       # el suelo solo en los puntos que hacen falta, sin huellas ni cráteres: 15 s en vez de minutos
    x, d = np.broadcast_arrays(np.float32(x), np.float32(d)); o = np.argsort(d.ravel(), kind="stable"); r = np.empty(x.size, np.float32); r[o] = t3.alto(x.ravel()[o][:, None], d.ravel()[o][:, None])[:, 0]; r = r.reshape(x.shape); return r if r.shape else float(r)
if __name__ == "__main__": t3.zs = alto; escribe(sys.argv[1], None, None, None)
