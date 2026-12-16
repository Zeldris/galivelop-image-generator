#!/usr/bin/env python3
"""Bocetos paramétricos de las cinco piezas OG de GV-15 (P-fary9y), 2026-12-15.

La geometría (cuentas, hueco del círculo, solapes, márgenes, puntos de cruce) la dibuja el código; el modelo solo
da el acabado (img2img a fuerza baja). Escribe SVG en un directorio y, si hay `rsvg-convert`, el PNG 1200x630 en
`examples/portal/referencias/`. Solo stdlib; el rasterizador es de la máquina, no del producto.

Uso: python3 docs/records/bocetos-parametricos-gv15.py [carpeta-svg]
"""
import math
import os
import shutil
import subprocess
import sys

W, H = 1200, 630
CX, CY = W / 2, H / 2
BG, AZURE, DEEP = "#03090f", "#1aa6df", "#0072a8"
PAPER, INK = "#fbfcfd", "#13212b"
HAIR = 1.6
REF = os.path.join(os.path.dirname(__file__), "..", "..", "examples", "portal", "referencias")


def svg(body, bg):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
            f'<rect width="{W}" height="{H}" fill="{bg}"/>{body}</svg>')


def line(x1, y1, x2, y2, col=DEEP, w=HAIR, op=1.0):
    return (f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{col}" '
            f'stroke-width="{w}" stroke-opacity="{op}" stroke-linecap="round"/>')


def circle(x, y, r, col=DEEP, w=HAIR, fill="none", op=1.0):
    return (f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{fill}" stroke="{col}" '
            f'stroke-width="{w}" stroke-opacity="{op}"/>')


def dot(x, y, r, col=AZURE):
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{col}"/>'


def poly(pts, col=DEEP, w=HAIR, fill="none"):
    p = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    return (f'<polygon points="{p}" fill="{fill}" stroke="{col}" stroke-width="{w}" '
            f'stroke-linejoin="round"/>')


def cube(cx, cy, s, col=DEEP, filled_top=False):
    """Cubo isométrico en contorno, de lado s; opcionalmente con la cara superior en azure plano."""
    dx, dy = s * math.cos(math.radians(30)), s * 0.5
    top = [(cx, cy - s), (cx + dx, cy - dy), (cx, cy), (cx - dx, cy - dy)]
    left = [(cx - dx, cy - dy), (cx, cy), (cx, cy + s), (cx - dx, cy + s - dy)]
    right = [(cx, cy), (cx + dx, cy - dy), (cx + dx, cy + s - dy), (cx, cy + s)]
    return (poly(top, col, HAIR, AZURE if filled_top else "none") + poly(left, col) + poly(right, col))


def arc(cx, cy, r, a0, a1, col, w=HAIR, op=1.0):
    x0, y0 = cx + r * math.cos(math.radians(a0)), cy + r * math.sin(math.radians(a0))
    x1, y1 = cx + r * math.cos(math.radians(a1)), cy + r * math.sin(math.radians(a1))
    large = 1 if (a1 - a0) % 360 > 180 else 0
    return (f'<path d="M{x0:.1f},{y0:.1f} A{r:.1f},{r:.1f} 0 {large} 1 {x1:.1f},{y1:.1f}" fill="none" '
            f'stroke="{col}" stroke-width="{w}" stroke-opacity="{op}" stroke-linecap="round"/>')


def servicios():
    b = []
    # Tres dibujos del mismo tamaño, uno arriba y dos abajo, cada uno de un tipo distinto.
    gx, gy = CX, 125
    pts = [(gx + 88 * math.sin(math.radians(72 * i)), gy - 88 * math.cos(math.radians(72 * i))) for i in range(5)]
    for i in range(5):
        for j in range(i + 1, 5):
            if j - i in (1, 4) or (i, j) in ((0, 2), (1, 3)):
                b.append(line(*pts[i], *pts[j]))
    b += [dot(x, y, 10, AZURE if i % 2 == 0 else DEEP) for i, (x, y) in enumerate(pts)]
    lx, ly = 300, 470
    b += [circle(lx - 40, ly, 86, AZURE), circle(lx + 40, ly, 86, DEEP), line(lx - 140, ly, lx + 140, ly, DEEP, 1.0)]
    rx, ry = 900, 470
    b += [cube(rx - 50, ry + 25, 48), cube(rx + 50, ry + 25, 48), cube(rx, ry - 50, 48, AZURE, True)]
    return svg("".join(b), BG)


def productos():
    b = [circle(CX, CY, 235, DEEP, 2.0)]
    pts = []
    for k in range(4):
        a = math.radians(45 + 90 * k)
        pts.append((CX + 150 * math.cos(a), CY + 150 * math.sin(a)))
    for k in range(4):
        b.append(line(*pts[k], *pts[(k + 1) % 4], DEEP, 1.2))
    for k, (x, y) in enumerate(pts):
        b.append(cube(x, y + 10, 30, DEEP, filled_top=k in (0, 2)))
    return svg("".join(b), BG)


def sobre():
    r = 150
    b = []
    for x in range(120, W - 100, 60):
        b.append(line(x, 60, x, H - 60, DEEP, 0.8, 0.28))
    for y in range(75, H - 60, 60):
        b.append(line(100, y, W - 100, y, DEEP, 0.8, 0.28))
    b += [line(CX, 30, CX, H - 30, DEEP, 1.0, 0.5), line(80, CY, W - 80, CY, DEEP, 1.0, 0.5)]
    # Vesica piscis: el centro de cada círculo está sobre la circunferencia del otro.
    b += [circle(CX - r / 2, CY, r, AZURE, 2.0), circle(CX + r / 2, CY, r, AZURE, 2.0)]
    h = r * math.sqrt(3) / 2
    b += [dot(CX, CY - h, 6), dot(CX, CY + h, 6)]
    return svg("".join(b), BG)


def taller():
    b = []
    for x in range(60, W, 60):
        b.append(line(x, 0, x, H, INK, 0.8, 0.22))
    for y in range(45, H, 60):
        b.append(line(0, y, W, y, INK, 0.8, 0.22))
    for x in range(60, W, 60):
        for y in (CY - 150, CY + 150):
            b.append(line(x, y - 5, x, y + 5, INK, 1.0, 0.5))
    # Curvas de nivel: superelipses algo onduladas, cada una más tenue; la mayor, a dos tercios del ancho.
    for i, (a, bb) in enumerate([(210, 130), (260, 158), (310, 186), (350, 205), (385, 220), (400, 228)]):
        pts = []
        for t in range(0, 360, 4):
            th = math.radians(t)
            wob = 1 + 0.012 * math.sin(3 * th + i) + 0.008 * math.sin(5 * th - i)
            c, s = math.cos(th), math.sin(th)
            n = 2.6
            x = a * wob * math.copysign(abs(c) ** (2 / n), c)
            y = bb * wob * math.copysign(abs(s) ** (2 / n), s)
            pts.append((CX + x, CY + y))
        p = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts) + "Z"
        b.append(f'<path d="{p}" fill="none" stroke="{DEEP}" stroke-width="{1.8 - 0.15 * i:.2f}" '
                 f'stroke-opacity="{1.0 - 0.14 * i:.2f}"/>')
    b += [line(CX - 12, CY, CX + 12, CY, INK, 1.2, 0.8), line(CX, CY - 12, CX, CY + 12, INK, 1.2, 0.8)]
    return svg("".join(b), PAPER)


def contacto():
    r, gap = 150, 24
    b = [arc(CX, CY, r, gap, 360 - gap, AZURE, 2.0)]
    nx, ny = CX + r, CY
    b.append(dot(nx, ny, 9))
    for k, (rad, op) in enumerate([(42, 1.0), (74, 0.6), (106, 0.3)]):
        b.append(arc(nx, ny, rad, -38, 38, DEEP, HAIR, op))
    return svg("".join(b), BG)


PIECES = {"servicios": servicios, "productos": productos, "sobre": sobre, "taller": taller, "contacto": contacto}


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    os.makedirs(out, exist_ok=True)
    rs = shutil.which("rsvg-convert")
    for name, fn in PIECES.items():
        path = os.path.join(out, f"gv15-{name}-param.svg")
        with open(path, "w") as fh:
            fh.write(fn())
        if rs:
            png = os.path.join(REF, f"gv15-{name}-param.png")
            subprocess.run([rs, "-w", str(W), "-h", str(H), "-o", png, path], check=True)
            print(png)


if __name__ == "__main__":
    main()
