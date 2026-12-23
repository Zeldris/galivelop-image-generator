"""Capturas reales de gvig (P-t4cpdy) sobre una copia temporal solo con Tarkor. Uso: capturas.py CARPETA ruta=nombre[=js] ..."""
import base64, json, os, shutil, subprocess, sys
from pathlib import Path
REPO = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(REPO)); os.chdir(REPO)
from tests import browser
out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
tmp = Path(browser.scratch_dir('gvig-capturas-')).resolve(); cfg, data = tmp / 'cfg', tmp / 'data'
real = Path.home() / '.local/share/gimg'
b = srv = None
try:
    cfg.mkdir(); (data / 'projects').mkdir(parents=True)
    subprocess.run(['cp', '-a', '--reflink=auto', str(real / 'projects/tarkor'), str(data / 'projects/')], check=True)
    subprocess.run(['cp', '-a', '--reflink=auto', str(REPO / 'examples/tarkor'), str(tmp / 'tarkor')], check=True)
    q = json.load(open(real / 'queue.json'))
    for k, v in q.items():                                  # solo lo terminado de Tarkor: nada que se pueda generar
        if isinstance(v, list): q[k] = [x for x in v if x['project'] == 'tarkor' and x['state'] == 'done']
    json.dump(q, open(data / 'queue.json', 'w'))
    os.environ.update(GVIG_CONFIG_HOME=str(cfg), GVIG_DATA_HOME=str(data), GVIG_LANG='es', GVIG_AUTOSTART='0')
    from gvig import server
    subprocess.run([sys.executable, '-m', 'gvig', 'project', 'add', str(tmp / 'tarkor')], check=True, stdout=subprocess.DEVNULL)
    srv = server.make_server(0); server.start_thread(srv)
    b = browser.Browser(lang='es-ES'); W, H = map(int, os.environ.get('TAM', '1920x1080').split('x')); page = b.new_page(width=W, height=H)
    def go(route):
        page.goto('http://127.0.0.1:%d/ui/index.html#%s' % (srv.port, route)); page.wait("document.querySelector('#main h1')", timeout=40)
        page.wait("document.documentElement.lang === 'es'", timeout=20); page.pump(2)
    for a in sys.argv[2:]:
        route, name, *js = a.split('=', 2); go(route)
        if js: print(name, 'js:', page.evaluate(js[0])); page.pump(2)
        page.wait("!document.body.innerText.includes('MIDIENDO')", timeout=40)
        page.evaluate("document.querySelectorAll('.toast button').forEach(x => x.click())"); page.pump(1)
        page.wait("[...document.images].filter(i => { const r = i.getBoundingClientRect(); return r.bottom > 0 && r.top < innerHeight; }).every(i => i.complete)", timeout=30)
        if isinstance(page, browser.CdpPage): d = page.call('Page.captureScreenshot', {'format': 'png'})
        else: d = page.conn.call('browsingContext.captureScreenshot', {'context': page.context})
        (out / (name + '.png')).write_bytes(base64.b64decode(d['data']))
        text = page.evaluate("[...document.querySelectorAll('body *')].filter(e => { const r = e.getBoundingClientRect(); return !e.children.length && r.height && r.bottom > 0 && r.top < innerHeight; }).map(e => e.innerText || '').filter(Boolean).join(' · ')")
        (out / (name + '.txt')).write_text(text)
        print(name, 'rutas:', [w for w in text.split() if '/home' in w or '@' in w and '.' in w][:5], 'rotas:',
              page.evaluate("[...document.images].filter(i => i.complete && !i.naturalWidth).map(i => (i.getAttribute('src') || 'sin src') + ' ' + i.className).join(' | ')"),
              'alto:', page.evaluate("document.documentElement.scrollHeight"))
    print('problemas:', b.take_problems()[:5])
finally:
    if b: b.close()
    if srv: srv.shutdown(); srv.server_close()
    shutil.rmtree(tmp, ignore_errors=True)            # la copia es mía, hecha arriba
