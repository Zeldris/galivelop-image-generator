"""Compara la maqueta quieta del Aullador Rojo con el animal del juego, en píxeles de su banner.
python parecido.py mascara.png [puntos.json]   |   python parecido.py --trazo hoja.png   (silueta medida, encima del banner)
Necesita numpy y Pillow. Las dos siluetas se miden con la misma función; lo interior de la maqueta (ojo, codos…), proyectando sus puntos 3D."""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

BANNER = Path.home() / "Desktop/Desarrollos/World-Maker-Fantasy/backend/uploads/images/fauna/aullador-rojo-macho-banner.png"
W, H, LARGO = 1983, 793, 1829                                    # nariz a punta de la cola: la base del porcentaje
VISTA = (59, -88, 1930)                                          # lo que encuadra la maqueta: izquierda, arriba y ancho, en píxeles del banner
# contorno del animal del juego, sin púas ni hebras sueltas; trazado a mano sobre recortes a 5x con rejilla de 20 px
SILUETA = [int(n) for n in """
111 524 120 514 135 500 147 488 150 480 148 470 149 462 160 450 172 436 179 425 181 410 184 390 187 365 184 345 180 328 181 312 192 324 202 338 216 358
226 375 232 395 245 390 250 387 258 370 268 353 280 343 284 358 289 375 294 391 300 389 360 379 450 372 550 364 600 360 650 350 700 345 750 343 800 343
850 346 900 350 950 356 1000 362 1080 372 1160 381 1200 386 1250 397 1300 410 1350 428 1400 446 1450 465 1500 483 1540 494 1600 502 1650 504 1700 503
1750 498 1780 488 1800 480 1850 474 1885 476 1905 488 1925 498 1940 516 1915 508 1895 512 1880 522 1860 535 1835 545 1815 556 1790 565 1770 574
1700 583 1650 586 1600 586 1550 582 1500 574 1450 563 1400 550 1350 538 1320 527 1290 517 1262 511 1265 525 1262 540 1250 552 1242 565 1232 582
1225 598 1195 603 1189 605 1182 602 1154 606 1152 597 1135 601 1143 588 1155 578 1175 576 1190 573 1200 550 1165 546 1140 530 1130 524 1115 530
1090 527 1080 537 1060 547 1040 560 1020 568 980 573 953 568 942 565 952 551 970 545 995 542 1010 537 1030 524 1020 518 1005 505 970 502 920 496
860 495 800 500 750 506 700 516 650 526 620 533 620 550 612 562 590 564 575 582 560 603 545 610 500 615 490 614 462 614 460 606 442 612 450 597
465 587 480 580 500 582 518 568 520 552 505 556 495 565 470 573 405 574 378 570 366 571 376 557 395 549 425 547 440 538 447 530 430 524 400 520
340 518 300 519 270 526 230 534 190 541 178 543 177 570 180 602 168 585 162 560 159 547 145 548 150 575 153 591 143 575 137 555 134 546 122 541
112 533""".split()]
# puntos interiores, leídos en los mismos recortes
DENTRO = {"ojo": (194, 485), "comisura": (207, 526), "raíz del sable": (168, 543), "base oreja, delante": (232, 425), "base oreja, detrás": (299, 440),
          "codo": (606, 515), "rodilla": (1124, 485), "corvejón": (1263, 530), "borde de placas en la nuca": (360, 411), "borde de placas en el lomo": (800, 362),
          "borde de placas en la cola": (1600, 519)}


def trazo():
    im = Image.new("L", (W, H))
    ImageDraw.Draw(im).polygon(SILUETA, fill=255)
    return np.array(im) > 127


def maqueta(path):
    """La máscara de la maqueta, llevada a los píxeles del banner."""
    im = Image.open(path).convert("L")
    k = im.width / VISTA[2]
    return np.array(im.transform((W, H), Image.Transform.AFFINE, (k, 0, -VISTA[0] * k, 0, k, -VISTA[1] * k), Image.Resampling.BILINEAR)) > 127


def medir(m):
    """Puntos y grosores que se leen en una silueta."""
    def punta(x0, x1, y0, y1, eje, signo):
        y, x = np.nonzero(m[y0:y1, x0:x1])
        i = np.argmin(signo * (x if eje == "x" else y))
        return int(x[i] + x0), int(y[i] + y0)
    liso = np.array(Image.fromarray(m.astype(np.uint8) * 255).filter(ImageFilter.MinFilter(13)).filter(ImageFilter.MaxFilter(13))) > 127   # sin púas
    fila = lambda x: np.nonzero(liso[300:, x])[0] + 300
    p = {"nariz": punta(60, 200, 490, 542, "x", 1), "punta oreja lejana": punta(130, 225, 200, 500, "y", 1), "punta oreja cercana": punta(245, 300, 250, 420, "y", 1),
         "punta sable cercano": punta(160, 215, 560, 660, "y", -1), "punta sable lejano": punta(120, 158, 550, 660, "y", -1),
         "garra delantera cercana": punta(400, 540, 585, 660, "x", 1), "garra delantera lejana": punta(330, 430, 540, 580, "x", 1),
         "garra trasera cercana": punta(1100, 1230, 582, 660, "x", 1), "garra trasera lejana": punta(900, 1020, 535, 580, "x", 1), "punta de la cola": punta(1700, W, 400, 620, "x", -1)}
    for n, x in {"cruz": 540, "cadera": 1190, "arranque de la cola": 1290}.items():
        p[n] = x, int(fila(x).min())
    return p, {x: int(np.ptp(fila(x))) for x in (330, 700, 900, 1300, 1500, 1700)}


if __name__ == "__main__":
    ref = trazo()
    if sys.argv[1] == "--trazo":
        im = Image.open(BANNER).convert("RGB")
        d = ImageDraw.Draw(im)
        d.line(SILUETA + SILUETA[:2], fill=(0, 255, 255), width=1)
        for q in DENTRO.values():
            d.ellipse([q[0] - 3, q[1] - 3, q[0] + 3, q[1] + 3], outline=(0, 255, 0))
        im.save(sys.argv[2])
        sys.exit()
    m = maqueta(sys.argv[1])
    (p, g), (q, h) = medir(ref), medir(m)
    p |= DENTRO
    if len(sys.argv) > 2:
        q |= json.loads(Path(sys.argv[2]).read_text())
    print(f"{'punto':28}{'juego':>12}{'maqueta':>14}{'error':>8}   % del largo")
    for n in p:
        if n in q:
            e = np.hypot(*np.subtract(p[n], q[n]))
            print(f"{n:28}{p[n][0]:>7},{p[n][1]:>4}{q[n][0]:>9.0f},{q[n][1]:>4.0f}{e:>8.1f}   {100 * e / LARGO:.2f}{'  <-- más del 2 %' if e > .02 * LARGO else ''}")
    for x in g:
        print(f"grosor en x={x:<16}{g[x]:>12}{h[x]:>14}{abs(g[x] - h[x]):>8}   {100 * abs(g[x] - h[x]) / LARGO:.2f}")
    cab = np.s_[:, :300]
    iou = lambda a, b: (a & b).sum() / (a | b).sum()
    print(f"solape (IoU): animal entero {iou(ref, m):.3f} · cabeza (x < 300) {iou(ref[cab], m[cab]):.3f}")
