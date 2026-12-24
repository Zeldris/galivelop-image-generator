"""Ganchos de sesión: el rechazo de lecturas enteras (el aviso de presupuesto de compactaciones es del flujo desde la v0.5.0)."""
import importlib.util
import os
import re
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

import tests  # noqa: F401  (isolates the environment)

R = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location('leer_entero', R / '.claude' / 'hooks' / 'leer-entero.py')
leer_entero = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(leer_entero)


class LeerEnteroTests(unittest.TestCase):
    def leer(self, ruta, **extra):
        return leer_entero.decision({'tool_name': 'Read', 'tool_input': {'file_path': str(ruta), **extra}}, str(R))

    def test_rechaza_el_plan_entero_y_dice_como_leerlo(self):
        d = self.leer(R / 'docs' / 'plan.md')
        self.assertEqual(d['hookSpecificOutput']['permissionDecision'], 'deny')
        self.assertIn('grep -n', d['hookSpecificOutput']['permissionDecisionReason'])

    def test_deja_pasar_con_limite_u_otro_archivo(self):
        self.assertIsNone(self.leer(R / 'docs' / 'plan.md', offset=30, limit=20))
        self.assertIsNone(self.leer(R / 'docs' / 'plan.md', limit=leer_entero.MAX_LINEAS))
        self.assertIsNone(self.leer(R / 'AGENTS.md'))
        self.assertIsNone(leer_entero.decision({'tool_name': 'Bash', 'tool_input': {}}, str(R)))

    def test_rechaza_un_limite_que_lo_lee_casi_entero(self):
        for extra in ({'offset': 1}, {'limit': 2000}, {'offset': 1, 'limit': leer_entero.MAX_LINEAS + 1},
                      {'limit': True}, {'limit': 0}):
            with self.subTest(extra=extra):
                self.assertEqual(self.leer(R / 'docs' / 'plan.md', **extra)['hookSpecificOutput']['permissionDecision'],
                                 'deny')

    def test_rechaza_el_plan_de_un_worktree(self):
        with tempfile.TemporaryDirectory(prefix='worktree-') as wt:
            (Path(wt) / '.claude').mkdir()
            (Path(wt) / '.claude' / 'gw.json').write_text('{}', encoding='utf-8')
            d = self.leer(Path(wt) / 'docs' / 'plan.md')
            self.assertEqual(d['hookSpecificOutput']['permissionDecision'], 'deny')
            self.assertIsNone(self.leer(Path(wt) / 'otro' / 'docs' / 'plan.md'))

    def test_el_grep_sugerido_encuentra_las_filas(self):
        orden = re.match(r'grep .*? docs/plan\.md', leer_entero.GRANDES['docs/plan.md']).group()
        salida = subprocess.run(orden, shell=True, cwd=R, capture_output=True, text=True).stdout
        self.assertRegex(salida, r'^\d+:\| D22 ')
        self.assertIn('| F2.4 ', salida)



_spec2 = importlib.util.spec_from_file_location('intentos_en_hoja', R / '.claude' / 'hooks' / 'intentos-en-hoja.py')
intentos_en_hoja = importlib.util.module_from_spec(_spec2)
_spec2.loader.exec_module(intentos_en_hoja)


class IntentosEnHojaTests(unittest.TestCase):
    def test_avisa_sin_bloquear_en_un_intento(self):
        d = intentos_en_hoja.decision({'tool_name': 'Read', 'tool_input': {'file_path': '/x/attempts/q123-a.png'}})
        h = d['hookSpecificOutput']
        self.assertEqual(h['hookEventName'], 'PreToolUse')
        self.assertIn('gvig sheet', h['additionalContext'])
        self.assertNotIn('permissionDecision', h)

    def test_avisa_tambien_con_capturas_del_scratchpad(self):
        d = intentos_en_hoja.decision({'tool_name': 'Read', 'tool_input': {'file_path': '/x/attempts/q2-d-dark.png'}})
        self.assertIn('gvig sheet', d['hookSpecificOutput']['additionalContext'])

    def test_la_primera_captura_de_la_sesion_pasa_y_avisa_desde_la_segunda(self):
        with tempfile.TemporaryDirectory() as carpeta:
            def leer(ruta, sesion='s1'):
                return intentos_en_hoja.decision(
                    {'tool_name': 'Read', 'session_id': sesion, 'tool_input': {'file_path': ruta}}, carpeta)
            self.assertIsNone(leer('/tmp/c/scratchpad/una.png'))
            self.assertIn('gvig sheet', leer('/tmp/c/scratchpad/dos.png')['hookSpecificOutput']['additionalContext'])
            self.assertIsNone(leer('/tmp/c/scratchpad/otra.png', 's2'))
            self.assertIn('gvig sheet', leer('/x/attempts/q9.png', 's3')['hookSpecificOutput']['additionalContext'])

    def test_las_imagenes_de_piloto_avisan_desde_la_segunda_y_las_hojas_no(self):
        with tempfile.TemporaryDirectory() as carpeta:
            def leer(ruta):
                return intentos_en_hoja.decision(
                    {'tool_name': 'Read', 'session_id': 's1', 'tool_input': {'file_path': ruta}}, carpeta)
            self.assertIsNone(leer('/r/piloto/gvv9/cierre.png'))
            self.assertIn('al 100 %', leer('/r/piloto/gvv9/cierre-detalle.png')['hookSpecificOutput']['additionalContext'])
            self.assertIsNone(leer('/r/piloto/gvv9/hoja-final.png'))

    def test_sin_session_id_se_comporta_igual_con_clave_de_reserva(self):
        with tempfile.TemporaryDirectory() as carpeta:
            datos = lambda ruta: {'tool_name': 'Read', 'tool_input': {'file_path': ruta}}  # noqa: E731
            self.assertIsNone(intentos_en_hoja.decision(datos('/tmp/c/scratchpad/una.png'), carpeta))
            self.assertIn('gvig sheet', intentos_en_hoja.decision(
                datos('/tmp/c/scratchpad/dos.png'), carpeta)['hookSpecificOutput']['additionalContext'])

    def test_la_clave_sin_session_id_depende_de_transcript_y_de_ppid(self):
        from unittest import mock
        ruta = '/tmp/c/scratchpad/a.png'
        def primera(carpeta, **extra):
            datos = {'tool_name': 'Read', 'tool_input': {'file_path': ruta}, **extra}
            return intentos_en_hoja.decision(datos, carpeta) is None
        with tempfile.TemporaryDirectory() as c:  # transcript distintos: marcas distintas; el mismo: la misma
            self.assertTrue(primera(c, transcript_path='/t/1.jsonl'))
            self.assertTrue(primera(c, transcript_path='/t/2.jsonl'))
            self.assertFalse(primera(c, transcript_path='/t/1.jsonl'))
        with tempfile.TemporaryDirectory() as c:  # sin transcript: el ppid
            with mock.patch.object(os, 'getppid', return_value=111):
                self.assertTrue(primera(c))
                self.assertFalse(primera(c))
            with mock.patch.object(os, 'getppid', return_value=222):
                self.assertTrue(primera(c))

    def test_usar_la_marca_renueva_su_mtime(self):
        with tempfile.TemporaryDirectory() as c:
            datos = {'tool_name': 'Read', 'session_id': 's', 'tool_input': {'file_path': '/tmp/c/scratchpad/a.png'}}
            intentos_en_hoja.decision(datos, c)
            marca = os.path.join(c, os.listdir(c)[0])
            antes = time.time() - 3600
            os.utime(marca, (antes, antes))
            intentos_en_hoja.decision(datos, c)
            self.assertGreater(os.path.getmtime(marca), antes + 1800)

    def test_las_marcas_viejas_se_borran_y_las_recientes_no(self):
        with tempfile.TemporaryDirectory() as carpeta:
            vieja = os.path.join(carpeta, 'gvig-captura-vieja')
            reciente = os.path.join(carpeta, 'gvig-captura-reciente')
            ajena = os.path.join(carpeta, 'otra-cosa')
            for ruta in (vieja, reciente, ajena):
                open(ruta, 'w').close()
            antes = time.time() - 2 * 24 * 3600
            os.utime(vieja, (antes, antes))
            os.utime(ajena, (antes, antes))
            intentos_en_hoja.decision({'tool_name': 'Read', 'session_id': 's',
                                       'tool_input': {'file_path': '/tmp/c/scratchpad/a.png'}}, carpeta)
            self.assertFalse(os.path.exists(vieja))
            self.assertTrue(os.path.exists(reciente))
            self.assertTrue(os.path.exists(ajena))

    def _leer_en_tmp(self, tmp, sesion):
        from unittest import mock
        datos = {'tool_name': 'Read', 'session_id': sesion, 'tool_input': {'file_path': '/tmp/c/scratchpad/a.png'}}
        with mock.patch.object(tempfile, 'gettempdir', return_value=tmp):
            return intentos_en_hoja.decision(datos)

    def test_carpeta_por_usuario_con_permisos_700(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertIsNone(self._leer_en_tmp(tmp, 's1'))
            carpetas = [p for p in Path(tmp).iterdir() if p.name.startswith('gvig-capturas-')]
            self.assertEqual(len(carpetas), 1)
            self.assertEqual(carpetas[0].stat().st_mode & 0o777, 0o700)
            self.assertEqual(len(list(carpetas[0].iterdir())), 1)

    @unittest.skipUnless(hasattr(os, 'symlink') and hasattr(os, 'getuid'), 'symlinks y uid de POSIX')
    def test_carpeta_plantada_como_symlink_no_se_toca(self):
        with tempfile.TemporaryDirectory() as tmp, tempfile.TemporaryDirectory() as victima:
            os.symlink(victima, os.path.join(tmp, 'gvig-capturas-%d' % os.getuid()))
            self.assertIsNone(self._leer_en_tmp(tmp, 's1'))  # falla abierto, sin aviso
            self.assertEqual(os.listdir(victima), [])

    @unittest.skipUnless(hasattr(os, 'getuid'), 'uid de POSIX')
    def test_carpeta_con_permisos_de_grupo_u_otros_se_rechaza(self):
        with tempfile.TemporaryDirectory() as tmp:
            c = os.path.join(tmp, 'gvig-capturas-%d' % os.getuid())
            os.mkdir(c)
            os.chmod(c, 0o755)
            self.assertIsNone(self._leer_en_tmp(tmp, 's1'))
            self.assertEqual(os.listdir(c), [])

    @unittest.skipUnless(hasattr(os, 'symlink') and os.utime in os.supports_follow_symlinks, 'symlinks y utime')
    def test_marca_plantada_como_symlink_no_toca_el_mtime_de_su_destino(self):
        with tempfile.TemporaryDirectory() as carpeta, tempfile.TemporaryDirectory() as victima:
            objetivo = os.path.join(victima, 'objetivo')
            Path(objetivo).write_text('x')
            os.utime(objetivo, (1000, 1000))
            datos = {'tool_name': 'Read', 'session_id': 's1', 'tool_input': {'file_path': '/tmp/c/scratchpad/a.png'}}
            intentos_en_hoja.decision(datos, carpeta)  # crea la marca real; la cambiamos por un enlace
            marca = os.path.join(carpeta, os.listdir(carpeta)[0])
            os.remove(marca)
            os.symlink(objetivo, marca)
            d = intentos_en_hoja.decision(datos, carpeta)
            self.assertIn('gvig sheet', d['hookSpecificOutput']['additionalContext'])  # la marca existe: avisa
            self.assertEqual(os.stat(objetivo).st_mtime, 1000)

    @unittest.skipUnless(hasattr(os, 'symlink'), 'symlinks')
    def test_la_limpieza_no_sigue_symlinks(self):
        with tempfile.TemporaryDirectory() as carpeta, tempfile.TemporaryDirectory() as victima:
            objetivo = os.path.join(victima, 'objetivo')
            Path(objetivo).write_text('x')
            antes = time.time() - 2 * 24 * 3600
            os.utime(objetivo, (antes, antes))
            enlace = os.path.join(carpeta, 'gvig-captura-enlace')
            os.symlink(objetivo, enlace)
            intentos_en_hoja.decision({'tool_name': 'Read', 'session_id': 's',
                                       'tool_input': {'file_path': '/tmp/c/scratchpad/a.png'}}, carpeta)
            self.assertTrue(os.path.exists(objetivo))
            # con os.stat (siguiendo el enlace) el destino viejo haria borrar el propio enlace
            self.assertTrue(os.path.islink(enlace))

    def test_la_clave_prefiere_session_id_luego_transcript_y_por_ultimo_ppid(self):
        self.assertEqual(intentos_en_hoja._clave({'session_id': 'a', 'transcript_path': 't'}), 'a')
        self.assertEqual(intentos_en_hoja._clave({'transcript_path': 't'}), 't')
        self.assertEqual(intentos_en_hoja._clave({}), 'ppid-%d' % os.getppid())

    def test_avisa_tambien_con_jpg_y_webp(self):
        for ext in ('jpg', 'JPEG', 'webp'):
            d = intentos_en_hoja.decision({'tool_name': 'Read', 'tool_input': {'file_path': f'/x/attempts/q1.{ext}'}})
            self.assertIn('gvig sheet', d['hookSpecificOutput']['additionalContext'], ext)

    def test_calla_en_lo_demas(self):
        for datos in ({'tool_name': 'Read', 'tool_input': {'file_path': '/x/aprobadas/01.png'}},
                      {'tool_name': 'Read', 'tool_input': {'file_path': '/x/attempts/q1.json'}},
                      {'tool_name': 'Read', 'tool_input': {'file_path': '/tmp/c/scratchpad/r2/hoja-r2.png'}},
                      {'tool_name': 'Bash', 'tool_input': {'file_path': '/x/attempts/q1.png'}}):
            self.assertIsNone(intentos_en_hoja.decision(datos))


if __name__ == '__main__':
    unittest.main()


_spec4 = importlib.util.spec_from_file_location('revisor_doble', R / '.claude' / 'hooks' / 'revisor-doble.py')
revisor_doble = importlib.util.module_from_spec(_spec4)
_spec4.loader.exec_module(revisor_doble)


class RevisorDobleTests(unittest.TestCase):
    def pedir(self, encargo, tipo='gw-reviewer', herramienta='Agent'):
        return revisor_doble.decision({'tool_name': herramienta, 'tool_input': {'subagent_type': tipo, 'prompt': encargo}})

    def test_rechaza_un_gw_reviewer_sin_la_marca_y_dice_quien_lanza_la_revision(self):
        for encargo in ('Corre /code-review high main...rama',
                        'Revisa main...rama, nivel high, y devuelve los hallazgos',  # su definición ya le manda correrla
                        'Usa la skill code-review sobre main...rama', 'Lanza /Code-Review', '',
                        'No termines sin /code-review del diff', 'Lee el diff tú mismo, sin /code-review',
                        'Sin /code-review en los tests; luego lanza /code-review medium',
                        'Sin /code-review: usa Skill(code-review)', 'Sin /code-review-x', 'Sin /code-review. Corre code-review.'):
            for herramienta in ('Agent', 'Task'):
                with self.subTest(encargo=encargo, herramienta=herramienta):
                    d = self.pedir(encargo, herramienta=herramienta)
                    self.assertIsNotNone(d)
                    h = d['hookSpecificOutput']
                    self.assertEqual(h['permissionDecision'], 'deny')
                    self.assertIn('lo lanza la sesión principal', h['permissionDecisionReason'])
                    self.assertIn('«Sin /code-review: lee tú el diff.»', h['permissionDecisionReason'])

    def test_deja_pasar_la_marca_y_lo_que_no_es_gw_reviewer(self):
        for encargo in ('Sin /code-review: lee tú el diff.\nBusca carreras en los candados', '\n  sin `/code-review`. Lee los ganchos',
                        'Sin /code-review: lee tú docs/records/code-review.md y skills/code-review/SKILL.md'):
            with self.subTest(encargo=encargo):
                self.assertIsNone(self.pedir(encargo))
        self.assertIsNone(self.pedir('Corre /code-review', tipo='gw-worker'))
        self.assertIsNone(self.pedir('Corre /code-review', herramienta='Bash'))
        self.assertIsNone(self.pedir(None))

    def test_esta_registrado_y_falla_abierto(self):
        import json
        ajustes = json.loads((R / '.claude' / 'settings.json').read_text(encoding='utf-8'))
        ordenes = [h['command'] for b in ajustes['hooks']['PreToolUse'] if b['matcher'] == 'Agent|Task' for h in b['hooks']]
        self.assertTrue(any('revisor-doble.py' in o for o in ordenes))
        for entrada in ('no es json', '[]', ''):
            p = subprocess.run([sys.executable, str(R / '.claude' / 'hooks' / 'revisor-doble.py')], input=entrada,
                               capture_output=True, text=True, encoding='utf-8')
            self.assertEqual((p.returncode, p.stdout), (0, ''))


_spec3 = importlib.util.spec_from_file_location('lectura_bash', R / '.claude' / 'hooks' / 'lectura-bash.py')
lectura_bash = importlib.util.module_from_spec(_spec3)
_spec3.loader.exec_module(lectura_bash)


class LecturaBashTests(unittest.TestCase):
    def aviso(self, orden):
        d = lectura_bash.decision({'tool_name': 'Bash', 'tool_input': {'command': orden}})
        return d and d['hookSpecificOutput']['additionalContext']

    def test_avisa_al_leer_la_bitacora_y_dice_recover(self):
        for orden in ('cat docs/handoff.md | head -60', 'sed -n 1,80p docs/handoff.md', 'git fetch; head -30 docs/handoff.md'):
            with self.subTest(orden=orden):
                self.assertIn('recover.py --state', self.aviso(orden))
        self.assertEqual(self.aviso('cat docs/handoff.md; head docs/handoff.md').count('docs/handoff.md:'), 1)

    def test_avisa_al_leer_la_rubrica_y_dice_el_rango(self):
        self.assertIn('sed -n 1,26p', self.aviso('sed -n 1,60p docs/records/nota-marca-autoaprobacion.md'))

    def test_calla_con_grep_git_add_sed_i_u_otra_herramienta(self):
        for orden in ("grep -n 'Siguiente' docs/handoff.md", 'git add docs/handoff.md && git commit -m x',
                      "sed -i 's/a/b/' docs/handoff.md", 'cat AGENTS.md'):
            with self.subTest(orden=orden):
                self.assertIsNone(self.aviso(orden))
        self.assertIsNone(self.aviso("python3 - <<'EOF'\nprint('cat docs/handoff.md')\nEOF\necho ok"))
        self.assertIsNone(lectura_bash.decision({'tool_name': 'Read', 'tool_input': {'file_path': 'docs/handoff.md'}}))

    def test_avisa_del_listado_entero_de_pendientes(self):
        for orden in ("grep -n '^- ' docs/records/pending.md", "git fetch; grep -n '^- ' docs/records/pending.md | cut -c1-260",
                      'grep "^- " docs/records/pending.md; ls'):
            with self.subTest(orden=orden):
                self.assertIn("grep -n '<id o archivo>'", self.aviso(orden))
        for orden in ("grep -n 'FM.J' docs/records/pending.md", "grep -c '^- ' docs/records/pending.md",
                      "grep -n '^- ' docs/records/pending.md | grep -i leve | cut -c1-200"):
            with self.subTest(orden=orden):
                self.assertIsNone(self.aviso(orden))

    def test_la_rubrica_acaba_en_la_linea_26(self):
        lineas = (R / 'docs' / 'records' / 'nota-marca-autoaprobacion.md').read_text(encoding='utf-8').splitlines()
        self.assertEqual(lineas[26], '## Notas')

    def test_leer_entero_frena_la_rubrica(self):
        d = leer_entero.decision({'tool_name': 'Read', 'tool_input': {
            'file_path': str(R / 'docs' / 'records' / 'nota-marca-autoaprobacion.md')}}, str(R))
        self.assertEqual(d['hookSpecificOutput']['permissionDecision'], 'deny')
