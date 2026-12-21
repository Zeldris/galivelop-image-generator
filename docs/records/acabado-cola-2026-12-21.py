"""Acabado de la cola del 2026-12-21 (P-g9ab36, Galivelop Share Dealer): de los intentos a `entregas/`.

No genera ni encola nada y no llama a gimg: lee los PNG de los intentos y escribe con ffmpeg (D6).

    python3 docs/records/acabado-cola-2026-12-21.py PIEZA=q... [PIEZA=q...] [--out CARPETA]

`q` es el número de cola del intento (`2120` o `q2120`) o la ruta de un PNG. Piezas:

    77-portada-shared-dealer-a, -b, -c   -> entregas/galivelop-shared-dealer/…png (1600x900) y …-mini.png (720x405)
    78-og-shared-dealer-a, -b            -> entregas/galivelop-shared-dealer/…png (1200x630)

PNG de color verdadero, sin metadatos (solo IHDR, IDAT e IEND). El candidato elegido se copia después en el Portal
como `src/img/galivelop-shared-dealer/77-portada-shared-dealer.png` y `tools/og/fuentes/galivelop-shared-dealer/og-base.png`
(lo hace el Portal, no este script). `--out` cambia la carpeta raíz (por defecto, `entregas/` del repo).
"""
import glob, os, shutil, struct, subprocess, sys, tempfile, zlib

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DATA = os.environ.get('GIMG_DATA_HOME') or os.path.expanduser('~/.local/share/gimg')
TMP = tempfile.mkdtemp()
BARE = ['-map_metadata', '-1', '-map_chapters', '-1', '-fflags', '+bitexact', '-flags:v', '+bitexact']


def ff(*args):
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', *args], check=True)


def source(value):
    """La imagen de un intento por su número de cola, o la ruta tal cual."""
    if os.path.exists(value):
        return value
    n = value.lstrip('q')
    if not n.isdigit():
        sys.exit('ni un número de cola ni un archivo: %r' % value)
    found = sorted(glob.glob(DATA + '/projects/*/orders/**/attempts/q%s.png' % n, recursive=True))
    if len(found) != 1:
        sys.exit('q%s: %d imágenes en %s (se esperaba una)' % (n, len(found), DATA))
    return found[0]


def cover(w, h):
    """Filtro que llena w x h sin deformar: escala hasta cubrir y recorta el centro."""
    return 'scale=%d:%d:force_original_aspect_ratio=increase:flags=lanczos,crop=%d:%d' % (w, h, w, h)


def strip_png(path):
    """Reescribe el PNG solo con IHDR, PLTE, tRNS, IDAT e IEND: fuera texto, fechas, perfiles y resolución."""
    data = open(path, 'rb').read()
    assert data[:8] == b'\x89PNG\r\n\x1a\n', path
    out, pos, kinds = [data[:8]], 8, []
    while pos < len(data):
        n, kind = struct.unpack('>I4s', data[pos:pos + 8])
        if kind in (b'IHDR', b'PLTE', b'tRNS', b'IDAT', b'IEND'):
            out.append(data[pos:pos + 12 + n]); kinds.append(kind)
        pos += 12 + n
    assert kinds[0] == b'IHDR' and kinds[-1] == b'IEND', kinds
    open(path, 'wb').write(b''.join(out))


def png_kinds(path):
    data, pos, kinds = open(path, 'rb').read(), 8, set()
    while pos < len(data):
        n, kind = struct.unpack('>I4s', data[pos:pos + 8])
        assert zlib.crc32(data[pos + 4:pos + 8 + n]) == struct.unpack('>I', data[pos + 8 + n:pos + 12 + n])[0], path
        kinds.add(kind.decode()); pos += 12 + n
    return kinds


def size_of(path):
    out = subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'stream=width,height', '-of',
                                   'csv=s=x:p=0', path], text=True)
    return out.strip().splitlines()[0]


def shown(path):
    return os.path.relpath(path, REPO) if path.startswith(REPO + os.sep) else path


def report(path, limit=None):
    n = os.path.getsize(path)
    if path.endswith('.jpg'):
        data = open(path, 'rb').read()
        assert b'Exif' not in data and b'Lavc' not in data and b'http' not in data, path
    else:
        kinds = png_kinds(path)
        extra = kinds - {'IHDR', 'PLTE', 'tRNS', 'IDAT', 'IEND', 'VP8', 'VP8L'}
        assert not extra, (path, extra)
    assert limit is None or n < limit, '%s pesa %d bytes, más que el tope de %d' % (path, n, limit)
    print('%s  %s  %.0f KB%s  sin metadatos' % (shown(path), size_of(path), n / 1024,
                                               '' if limit is None else ' (< %d KB)' % (limit // 1024)))


def png(src, dst, vf):
    """PNG de color verdadero sin metadatos."""
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    full = TMP + '/full.png'
    ff('-i', src, '-vf', vf, '-frames:v', '1', *BARE, '-pix_fmt', 'rgb24', '-compression_level', '9', '-pred', 'mixed', full)
    strip_png(full); shutil.copy(full, dst)


def expect(path, size):
    assert size_of(path) == size, '%s mide %s y no %s' % (path, size_of(path), size)
    report(path)


def portada(name):
    def run(src, root):
        dst = '%s/galivelop-shared-dealer/%s' % (root, name)
        png(src, dst + '.png', cover(1600, 900)); expect(dst + '.png', '1600x900')
        png(src, dst + '-mini.png', cover(720, 405)); expect(dst + '-mini.png', '720x405')
    return run


def og(name):
    def run(src, root):
        dst = '%s/galivelop-shared-dealer/%s.png' % (root, name)
        png(src, dst, cover(1200, 630)); expect(dst, '1200x630')
    return run


PIECES = {'77-portada-shared-dealer-' + c: portada('77-portada-shared-dealer-' + c) for c in 'abc'}
PIECES.update({'78-og-shared-dealer-' + c: og('78-og-shared-dealer-' + c) for c in 'ab'})


def main(argv):
    root = REPO + '/entregas'
    if '--out' in argv:
        i = argv.index('--out'); root = os.path.abspath(argv[i + 1]); argv = argv[:i] + argv[i + 2:]
    if not argv or '-h' in argv or '--help' in argv:
        sys.exit(__doc__)
    jobs = []
    for arg in argv:
        name, _, value = arg.partition('=')
        if name not in PIECES or not value:
            sys.exit('no entiendo %r; piezas: %s' % (arg, ', '.join(PIECES)))
        jobs.append((name, PIECES[name], source(value)))
    for name, run, src in jobs:
        print('%s <- %s' % (name, src)); run(src, root)


if __name__ == '__main__':
    main(sys.argv[1:])
