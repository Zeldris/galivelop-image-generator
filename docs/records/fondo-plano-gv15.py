#!/usr/bin/env python3
"""Retoque determinista de las OG oscuras de GV-15: lleva a fondo plano #03090f lo que está por debajo de un umbral.

Quita las manchas de luz y la viñeta que deja Z-Image sobre casi negro, sin tocar las líneas (que quedan por encima).
Uso: fondo-plano-gv15.py entrada.png salida.png   (necesita ffmpeg; no es parte del producto)
"""
import subprocess
import sys

BG = (3, 9, 15)


def expr(bg):
    return f"if(lt(val,30),{bg},if(lt(val,48),{bg}+(val-{bg})*(val-30)/18,val))"


src, dst = sys.argv[1:3]
vf = "lutrgb=" + ":".join(f"{c}='{expr(v)}'" for c, v in zip("rgb", BG))
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", src, "-vf", vf, dst], check=True)
