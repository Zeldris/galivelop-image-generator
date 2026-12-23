"""Acabado de la cola del 2026-12-23: de los intentos a `entregas/`. No genera ni encola nada.

    python3 docs/records/acabado-cola-2026-12-23.py PIEZA=q... [PIEZA=q...] [--out CARPETA]

Piezas: 79-portada-marketplace-a, -b (1600x900 y -mini 720x405) y 80-og-marketplace-a (1200x630) ->
`entregas/galivelop-marketplace/`; apertura-fondo-miniatura (1280x720) -> `entregas/galivelop-social-manage/apertura/`.
Las funciones son las de `acabado-cola-2026-12-21.py`; para un intento nuevo basta añadir su nombre a `PIECES`.
"""
import importlib.util, os
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('base', HERE + '/acabado-cola-2026-12-21.py')
base = importlib.util.module_from_spec(spec); spec.loader.exec_module(base)


def piece(folder, name, *sizes):
    """`sizes`: (sufijo, ancho, alto) de cada PNG que sale del intento."""
    def run(src, root):
        for suffix, w, h in sizes:
            dst = '%s/%s/%s%s.png' % (root, folder, name, suffix)
            base.png(src, dst, base.cover(w, h)); base.expect(dst, '%dx%d' % (w, h))
    return run


MK, SM = 'galivelop-marketplace', 'galivelop-social-manage/apertura'
base.PIECES = {'79-portada-marketplace-' + c: piece(MK, '79-portada-marketplace-' + c, ('', 1600, 900), ('-mini', 720, 405))
               for c in 'ab'}
base.PIECES['80-og-marketplace-a'] = piece(MK, '80-og-marketplace-a', ('', 1200, 630))
base.PIECES['apertura-fondo-miniatura'] = piece(SM, 'fondo-miniatura', ('', 1280, 720))
base.__doc__ = __doc__

if __name__ == '__main__':
    import sys
    base.main(sys.argv[1:])
