"""Recolorea el acento (banderín y franja) de una pieza sin tocar el resto: python3 ... ENTRADA SALIDA #acento BANDERIN FRANJA

Cada caja es x0,y0,x1,y1 en píxeles de la entrada. En la franja, que linda con crema y negro, cada píxel cambia en
proporción a su azul (b - r); en el banderín, rodeado de mar, solo cambian los píxeles más azules que el mar.
"""
import subprocess, sys

src, dst, accent, *boxes = sys.argv[1:]
T = [int(accent.lstrip('#')[i:i + 2], 16) for i in (0, 2, 4)]
w, h = map(int, subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'stream=width,height', '-of',
                                         'csv=s=x:p=0', src], text=True).split('x'))
raw = bytearray(subprocess.check_output(['ffmpeg', '-v', 'error', '-i', src, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-']))
for n, box in enumerate(boxes):
    x0, y0, x1, y1 = map(int, box.split(','))
    if not (0 <= x0 < x1 <= w and 0 <= y0 < y1 <= h):
        sys.exit('caja fuera de la imagen de %dx%d: %s' % (w, h, box))
    idx = [(y * w + x) * 3 for y in range(y0, y1) for x in range(x0, x1)]
    top = sorted(idx, key=lambda i: raw[i] - raw[i + 2])[:max(1, len(idx) // 5)]  # the bluest fifth: the ink itself
    S = [sorted(raw[i + k] for i in top)[len(top) // 2] for k in range(3)]
    span = S[2] - S[0]
    for i in idx:
        q = (raw[i + 2] - raw[i]) / span
        q = min(1, max(0, (q - .72) / .13)) if n == 0 else min(1, max(0, q))
        for k in range(3):
            raw[i + k] = min(255, max(0, round(raw[i + k] + q * (T[k] - S[k]))))
    print('caja %d: #%02x%02x%02x -> %s' % (n, *S, accent))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (w, h), '-i', '-',
                '-map_metadata', '-1', dst], input=bytes(raw), check=True)
