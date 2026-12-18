#!/usr/bin/env python3
"""Tres piezas OG de GV-15 (P-fary9y) redibujadas de forma paramétrica, 2026-12-17: og-servicios (composición
hacia el centro, dentro de x 325..875 e y 60..570), og-taller (isobatas limpias, un solo tono, sin cruces) y
og-contacto (tres arcos visibles, sin marca bajo el punto). Sin modelo ni cola de gimg: SVG propio, rasterizado
con `rsvg-convert` (antialias) y JPEG base sin metadatos con `ffmpeg`. Determinista: mismas entradas, mismos bytes.
No es parte del producto: el rasterizador y el codificador son los de la máquina.

Uso: python3 docs/records/og-parametricas-gv15.py [carpeta-de-salida]
     (por omisión entregas/galivelop/propuestas; escribe og-{servicios,taller,contacto}-v2.jpg)
"""
import math
import os
import subprocess
import sys
import tempfile

W, H = 1200, 630
CX, CY = W / 2, H / 2
BG, PAPER, INK = "#02090f", "#fbfcfd", "#13212b"   # fondo medido en og-productos / og-sobre
LINE, FILL, AZURE = "#0a88c0", "#0e94d2", "#1aa6df"  # trazo y relleno medidos en las hermanas aceptadas
STROKE = 1.5                                        # grosor de las hermanas
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "entregas", "galivelop", "propuestas")


def svg(body, bg):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
            f'<rect width="{W}" height="{H}" fill="{bg}"/>{body}</svg>')


def line(x1, y1, x2, y2, col=LINE, w=STROKE, op=1.0):
    return (f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" stroke="{col}" '
            f'stroke-width="{w}" stroke-opacity="{op}" stroke-linecap="round"/>')


def circle(x, y, r, col=LINE, w=STROKE, fill="none"):
    return f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r:.2f}" fill="{fill}" stroke="{col}" stroke-width="{w}"/>'


def poly(pts, fill="none"):
    p = " ".join(f"{x:.2f},{y:.2f}" for x, y in pts)
    return f'<polygon points="{p}" fill="{fill}" stroke="{LINE}" stroke-width="{STROKE}" stroke-linejoin="round"/>'


def cube(cx, cy, s, filled_top=False):
    dx, dy = s * math.cos(math.radians(30)), s * 0.5
    top = [(cx, cy - s), (cx + dx, cy - dy), (cx, cy), (cx - dx, cy - dy)]
    left = [(cx - dx, cy - dy), (cx, cy), (cx, cy + s), (cx - dx, cy + s - dy)]
    right = [(cx, cy), (cx + dx, cy - dy), (cx + dx, cy + s - dy), (cx, cy + s)]
    return poly(top, FILL if filled_top else "none") + poly(left) + poly(right)


def arc(cx, cy, r, a0, a1, col, w):
    x0, y0 = cx + r * math.cos(math.radians(a0)), cy + r * math.sin(math.radians(a0))
    x1, y1 = cx + r * math.cos(math.radians(a1)), cy + r * math.sin(math.radians(a1))
    large = 1 if (a1 - a0) % 360 > 180 else 0
    return (f'<path d="M{x0:.2f},{y0:.2f} A{r:.2f},{r:.2f} 0 {large} 1 {x1:.2f},{y1:.2f}" fill="none" '
            f'stroke="{col}" stroke-width="{w}" stroke-linecap="round"/>')


def servicios():
    """Triángulo equilibrado dentro de x 325..875, y 60..570: grafo arriba, círculos abajo-izq, cubos abajo-der."""
    b = []
    gx, gy, gr = CX, 170, 92
    pts = [(gx + gr * math.sin(math.radians(72 * i)), gy - gr * math.cos(math.radians(72 * i))) for i in range(5)]
    for i in range(5):
        for j in range(i + 1, 5):
            if j - i in (1, 4) or (i, j) in ((0, 2), (1, 3)):
                b.append(line(*pts[i], *pts[j]))
    b += [circle(x, y, 9, FILL, 0, FILL) for x, y in pts]
    lx, ly, r = 455, 470, 76
    b += [circle(lx - 35, ly, r), circle(lx + 35, ly, r), line(lx - 120, ly, lx + 120, ly, LINE, 1.0)]
    # Grupo de cubos de la original (s 48, desfase 50 y 75: 184x171 px) escalado x1,13, sin acercar los cubos.
    k, rx, ry = 1.13, 762, 427
    b += [cube(rx - 50 * k, ry + 75 * k, 48 * k), cube(rx + 50 * k, ry + 75 * k, 48 * k), cube(rx, ry, 48 * k, True)]
    return svg("".join(b), BG)


def taller():
    b = []
    for x in range(60, W, 60):
        b.append(line(x, 0, x, H, INK, 1.0, 0.14))
    for y in range(45, H, 60):
        b.append(line(0, y, W, y, INK, 1.0, 0.14))
    for x in range(60, W, 60):
        for y in (CY - 150, CY + 150):
            b.append(line(x, y - 5, x, y + 5, INK, 1.0, 0.45))
    # Seis isobatas cerradas: superelipses con la misma ondulación (copias escaladas: no se cruzan ni se tocan);
    # un solo color, más finas hacia fuera, sin variar el tono por tramos.
    for i, (a, bb) in enumerate([(210, 130), (255, 160), (300, 190), (340, 215), (375, 238), (405, 258)]):
        pts = []
        for t in range(360):
            th = math.radians(t)
            wob = 1 + 0.012 * math.sin(3 * th) + 0.008 * math.sin(5 * th)
            c, s = math.cos(th), math.sin(th)
            pts.append((CX + a * wob * math.copysign(abs(c) ** (2 / 2.6), c),
                        CY + bb * wob * math.copysign(abs(s) ** (2 / 2.6), s)))
        p = "M" + " L".join(f"{x:.2f},{y:.2f}" for x, y in pts) + "Z"
        b.append(f'<path d="{p}" fill="none" stroke="#1a7fb8" stroke-width="{2.0 - 0.15 * i:.2f}" '
                 f'stroke-linejoin="round"/>')
    b += [line(CX - 12, CY, CX + 12, CY, INK, 1.2, 0.8), line(CX, CY - 12, CX, CY + 12, INK, 1.2, 0.8)]
    return svg("".join(b), PAPER)


def contacto():
    r, gap = 150, 24
    b = [arc(CX, CY, r, gap, 360 - gap, AZURE, 2.0)]
    nx, ny = CX + r, CY
    b.append(f'<circle cx="{nx}" cy="{ny}" r="9" fill="{AZURE}"/>')
    for rad in (42, 74, 106):   # los tres con el mismo trazo y color (#0072a8 o más claro)
        b.append(arc(nx, ny, rad, -38, 38, "#1498d2", 2.0))
    return svg("".join(b), BG)


PIECES = {"servicios": servicios, "taller": taller, "contacto": contacto}


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else OUT
    os.makedirs(out, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        for name, fn in PIECES.items():
            sv, png = os.path.join(tmp, name + ".svg"), os.path.join(tmp, name + ".png")
            with open(sv, "w") as fh:
                fh.write(fn())
            subprocess.run(["rsvg-convert", "-w", str(W), "-h", str(H), "-o", png, sv], check=True)
            dst = os.path.join(out, f"og-{name}-v2.jpg")
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", png, "-map_metadata", "-1", "-fflags", "+bitexact",
                            "-flags:v", "+bitexact", "-c:v", "mjpeg", "-q:v", "2", "-pix_fmt", "yuvj444p", dst],
                           check=True)
            print(dst, os.path.getsize(dst))


if __name__ == "__main__":
    main()
