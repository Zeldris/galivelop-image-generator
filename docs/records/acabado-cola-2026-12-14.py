"""Acabado de la cola nocturna del 2026-12-14: de los intentos ya generados a los archivos de `entregas/`.

No genera ni encola nada y no llama a gimg: lee los PNG de los intentos y escribe con ffmpeg y rsvg-convert (D6).

    python3 docs/records/acabado-cola-2026-12-14.py PIEZA=q... [PIEZA=q...] [--out CARPETA]

`q` es el número de cola del intento (`2057` o `q2057`) o la ruta de un PNG. Piezas:

    og-inicio-a, og-inicio-b              fondo + monograma GV al centro -> entregas/galivelop/og-inicio-X.png
                                          (1200x630, PNG de menos de 300 KB, sin metadatos; si solo cabe con una
                                          paleta de menos de 128 colores, deja también og-inicio-X.jpg)
    portada-inicio-a, -b, -c              -> entregas/galivelop/portada-inicio-X.webp (1600x900, menos de 200 KB)
    76-tarjeta-marketplace-a, -b, -c        -> entregas/galivelop-marketplace/…png (1600x900) y …-mini.png (720x405)
    74-og-tarkor-oro                      -> entregas/tarkor/74-og-tarkor-oro.png (1200x630)

Sin `=q` (no salen de la cola):

    74-og-tarkor-oro-recolor              la q1438 con la cuenta en oro pintada por código (la base del pedido 74)
    75-icono-gvmk                         copia el SVG del icono GVMK de piloto/ a entregas/galivelop-marketplace/

`--out` cambia la carpeta raíz (por defecto, `entregas/` del repo); sirve para probar sin tocar las entregas.
"""
import glob, os, shutil, struct, subprocess, sys, tempfile, zlib

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DATA = os.environ.get('GIMG_DATA_HOME') or os.path.expanduser('~/.local/share/gimg')
TMP = tempfile.mkdtemp()
PNG_MAX, WEBP_MAX = 300 * 1024, 200 * 1024
LOGO_SIDE = 220  # lado del monograma sobre el OG de 1200x630: un 35 % del alto, en el centro
# public/marca/gv-logo.svg de zeldris/galivelop (copiado el 2026-12-14; aquí para que el acabado no dependa de otro repo)
GV_LOGO = '''<svg xmlns="http://www.w3.org/2000/svg" width="128" height="128" viewBox="0 0 128 128">
  <path d="M0 0H100L128 28V128H0Z" fill="#1aa6df"/>
  <g fill="none" stroke="#ffffff" stroke-width="12" stroke-linecap="round" stroke-linejoin="round">
    <path d="M55.4 45.6 A24 24 0 1 0 64 64"/>
    <path d="M50 64 H80"/>
    <path d="M71 40 L89.5 88 L108 40"/>
  </g>
</svg>
'''
ICON = REPO + '/piloto/portal-marca/portal-web-final/galivelop-marketplace/svg/75-icono-galivelop-marketplace-gvmk.svg'
RECOLOR = REPO + '/examples/portal/referencias/74-og-tarkor-oro-desde-q1438.png'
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


def webp_kinds(path):
    data = open(path, 'rb').read()
    assert data[:4] == b'RIFF' and data[8:12] == b'WEBP', path
    pos, kinds = 12, set()
    while pos + 8 <= len(data):
        kind, n = struct.unpack('<4sI', data[pos:pos + 8])
        kinds.add(kind.decode().strip()); pos += 8 + n + (n & 1)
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
        kinds = webp_kinds(path) if path.endswith('.webp') else png_kinds(path)
        extra = kinds - {'IHDR', 'PLTE', 'tRNS', 'IDAT', 'IEND', 'VP8', 'VP8L'}
        assert not extra, (path, extra)
    assert limit is None or n < limit, '%s pesa %d bytes, más que el tope de %d' % (path, n, limit)
    print('%s  %s  %.0f KB%s  sin metadatos' % (shown(path), size_of(path), n / 1024,
                                               '' if limit is None else ' (< %d KB)' % (limit // 1024)))


def png(src, dst, vf, limit=None, extra_inputs=(), complex_filter=None):
    """PNG sin metadatos; con `limit`, baja de color de verdad a paleta (256, 128, 64, 32) hasta caber."""
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    full = TMP + '/full.png'
    inputs = ['-i', src]
    for extra in extra_inputs: inputs += ['-i', extra]
    graph = ['-filter_complex', complex_filter] if complex_filter else ['-vf', vf]
    ff(*inputs, *graph, '-frames:v', '1', *BARE, '-pix_fmt', 'rgb24', '-compression_level', '9', '-pred', 'mixed', full)
    strip_png(full)
    if limit is None or os.path.getsize(full) < limit:
        shutil.copy(full, dst); return 'color de verdad'
    for dither in ('sierra2_4a', 'none'):
        for colors in (256, 128, 64, 32):
            cand = TMP + '/pal.png'
            ff('-i', full, '-filter_complex',
               '[0]split[a][b];[a]palettegen=max_colors=%d:reserve_transparent=0:stats_mode=full[p];'
               '[b][p]paletteuse=dither=%s' % (colors, dither),
               '-frames:v', '1', *BARE, '-compression_level', '9', cand)
            strip_png(cand)
            if os.path.getsize(cand) < limit:
                shutil.copy(cand, dst)
                if colors < 128:  # el pedido admite JPEG: se deja al lado por si la paleta corta se nota
                    jpeg(full, dst[:-4] + '.jpg', limit)
                return 'paleta de %d colores, tramado %s' % (colors, dither)
    sys.exit('%s: ni con paleta de 32 colores baja de %d KB' % (dst, limit // 1024))


def jpeg(src, dst, limit):
    """JPEG sin metadatos de un PNG ya compuesto: la calidad más alta que cabe en `limit`."""
    for q in (2, 3, 4, 5, 7, 9, 12):
        ff('-i', src, '-frames:v', '1', *BARE, '-pix_fmt', 'yuvj444p', '-q:v', str(q), dst)
        if os.path.getsize(dst) < limit:
            print('  paleta corta: también en JPEG (q:v %d)' % q); report(dst, limit); return
    os.remove(dst)


def webp(src, dst, vf, limit):
    """WebP con pérdida, sin metadatos: la calidad más alta de la escalera que cabe en `limit`."""
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    for quality in (92, 88, 84, 80, 76, 72, 66, 60, 52, 44):
        ff('-i', src, '-vf', vf, '-frames:v', '1', *BARE, '-c:v', 'libwebp', '-quality', str(quality),
           '-compression_level', '6', '-preset', 'picture', dst)
        if os.path.getsize(dst) < limit:
            return 'calidad %d' % quality
    sys.exit('%s: ni a calidad 44 baja de %d KB' % (dst, limit // 1024))


def og_inicio(letter):
    def run(src, root):
        logo = TMP + '/gv-logo.png'
        subprocess.run(['rsvg-convert', '-w', str(LOGO_SIDE), '-h', str(LOGO_SIDE), '-o', logo], input=GV_LOGO.encode(),
                       check=True)
        dst = '%s/galivelop/og-inicio-%s.png' % (root, letter)
        how = png(src, dst, None, PNG_MAX, extra_inputs=(logo,),
                  complex_filter='[0]%s[bg];[bg][1]overlay=(W-w)/2:(H-h)/2:format=auto' % cover(1200, 630))
        print('  monograma GV de %d px al centro; %s' % (LOGO_SIDE, how)); report(dst, PNG_MAX)
    return run


def portada_inicio(letter):
    def run(src, root):
        dst = '%s/galivelop/portada-inicio-%s.webp' % (root, letter)
        print('  ' + webp(src, dst, cover(1600, 900), WEBP_MAX)); report(dst, WEBP_MAX)
    return run


def tarjeta(letter):
    def run(src, root):
        dst = '%s/galivelop-marketplace/76-tarjeta-marketplace-%s' % (root, letter)
        png(src, dst + '.png', cover(1600, 900)); report(dst + '.png')
        png(src, dst + '-mini.png', cover(720, 405)); report(dst + '-mini.png')
    return run


def og_tarkor(name):
    def run(src, root):
        dst = '%s/tarkor/%s.png' % (root, name)
        png(src, dst, cover(1200, 630)); report(dst)
    return run


def icono(_src, root):
    dst = root + '/galivelop-marketplace/75-icono-galivelop-marketplace-gvmk.svg'
    os.makedirs(os.path.dirname(dst), exist_ok=True); shutil.copy(ICON, dst)
    print('%s  copiado de piloto/' % shown(dst))


PIECES = {'74-og-tarkor-oro': og_tarkor('74-og-tarkor-oro')}
PIECES.update({'og-inicio-' + c: og_inicio(c) for c in 'abc'})
PIECES.update({'portada-inicio-' + c: portada_inicio(c) for c in 'abc'})
PIECES.update({'76-tarjeta-marketplace-' + c: tarjeta(c) for c in 'abc'})
FIXED = {'74-og-tarkor-oro-recolor': (og_tarkor('74-og-tarkor-oro-recolor'), RECOLOR), '75-icono-gvmk': (icono, ICON)}


def main(argv):
    root = REPO + '/entregas'
    if '--out' in argv:
        i = argv.index('--out'); root = os.path.abspath(argv[i + 1]); argv = argv[:i] + argv[i + 2:]
    if not argv or '-h' in argv or '--help' in argv:
        sys.exit(__doc__)
    jobs = []
    for arg in argv:
        name, _, value = arg.partition('=')
        if name in FIXED and not value:
            run, src = FIXED[name]
            if not os.path.exists(src): sys.exit('%s: falta %s' % (name, src))
            jobs.append((name, run, src))
        elif name in PIECES and value:
            jobs.append((name, PIECES[name], source(value)))
        else:
            sys.exit('no entiendo %r; piezas: %s; sin =q: %s' % (arg, ', '.join(PIECES), ', '.join(FIXED)))
    for name, run, src in jobs:
        print('%s <- %s' % (name, src)); run(src, root)


if __name__ == '__main__':
    main(sys.argv[1:])
