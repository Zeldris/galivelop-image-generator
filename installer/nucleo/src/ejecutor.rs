//! Lanzar programas externos, detrás de un trait para poder probar sin ellos. Adaptado del de GVTerm.

use std::collections::HashMap;
use std::ffi::OsString;
use std::fmt;
use std::io::{ErrorKind, Read};
use std::path::{Path, PathBuf};
use std::process::{Command, Stdio};
use std::sync::{Arc, Mutex, MutexGuard};
use std::time::{Duration, Instant};

#[derive(Clone, Debug, PartialEq, Eq)]
pub struct Salida {
    /// `None` si el proceso murió por una señal.
    pub codigo: Option<i32>,
    pub stdout: String,
    pub stderr: String,
}

impl Salida {
    pub fn exito(&self) -> bool {
        self.codigo == Some(0)
    }
}

#[derive(Clone, Debug, PartialEq, Eq)]
pub enum ErrorEjecutar {
    /// El programa no existe o no está en el `PATH`.
    NoEncontrado,
    /// No acabó en el plazo y se paró.
    Plazo(Duration),
    /// Escribió más de [`MAX_SALIDA`] y se paró.
    SalidaEnorme,
    /// El Instalador se está cerrando.
    Cerrado,
    Io(String),
}

impl fmt::Display for ErrorEjecutar {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            ErrorEjecutar::NoEncontrado => write!(f, "no se encontró el programa"),
            ErrorEjecutar::Plazo(p) => write!(f, "no respondió en {} s", p.as_secs()),
            ErrorEjecutar::SalidaEnorme => {
                write!(f, "escribió más de {} MiB", MAX_SALIDA >> 20)
            }
            ErrorEjecutar::Cerrado => write!(f, "el Instalador se está cerrando"),
            ErrorEjecutar::Io(d) => write!(f, "no se pudo lanzar el programa: {d}"),
        }
    }
}

impl std::error::Error for ErrorEjecutar {}

pub trait Ejecutor {
    /// Lanza `programa` sin nada en la entrada estándar y espera como mucho `plazo`.
    fn ejecutar(
        &self,
        programa: &str,
        args: &[&str],
        plazo: Duration,
    ) -> Result<Salida, ErrorEjecutar>;
}

/// Lo que se guarda como mucho de cada salida.
pub const MAX_SALIDA: usize = 4 << 20;
/// Lo que se espera a los tubos una vez acabado el hijo: un nieto que siga vivo puede tenerlos abiertos.
const ESPERA_TUBOS: Duration = Duration::from_secs(2);
const PASO_ESPERA: Duration = Duration::from_millis(20);

#[derive(Default)]
struct Vivos {
    cerrado: bool,
    siguiente: u64,
    /// Identificador de cada llamada en marcha y el pid de su hijo, que es también su grupo.
    grupos: HashMap<u64, u32>,
}

/// Lanza procesos de verdad. Sus clones comparten la lista de órdenes en marcha, que [`Self::cerrar`] para.
#[derive(Clone, Default)]
pub struct EjecutorSistema {
    vivos: Arc<Mutex<Vivos>>,
}

fn bloquear<T>(m: &Mutex<T>) -> MutexGuard<'_, T> {
    m.lock().unwrap_or_else(|e| e.into_inner())
}

/// Para el grupo de procesos entero (el hijo y lo que lanzó). Sin `libc`: la orden `kill`, con el grupo en negativo.
fn parar_grupo(pid: u32) {
    let _ = Command::new("kill")
        .args(["-KILL", "--", &format!("-{pid}")])
        .env_remove("LD_LIBRARY_PATH")
        .stdin(Stdio::null())
        .stdout(Stdio::null())
        .stderr(Stdio::null())
        .status();
}

/// El `PATH` de las órdenes: el heredado con `<casa>/.local/bin` al final si falta. Es donde queda el lanzador `gvig`,
/// y el escritorio (un AppImage abierto con doble clic) no lo pone. Sin `PATH` heredado, no se toca.
fn path_de_ordenes(heredado: Option<OsString>, casa: Option<&Path>) -> Option<OsString> {
    let mut rutas: Vec<PathBuf> = std::env::split_paths(heredado.as_deref()?).collect();
    if let Some(local) = casa.map(|c| c.join(".local").join("bin"))
        && !rutas.contains(&local)
    {
        rutas.push(local);
    }
    std::env::join_paths(rutas).ok().or(heredado)
}

/// La orden lista para lanzar, en su propio grupo, desde la carpeta personal (la heredada puede estar dentro del
/// montaje del AppImage) y sin el `LD_LIBRARY_PATH` del AppImage.
fn preparar(
    programa: &str,
    args: &[&str],
    casa: Option<PathBuf>,
    path: Option<OsString>,
) -> Command {
    let mut orden = Command::new(programa);
    orden
        .args(args)
        .env_remove("LD_LIBRARY_PATH")
        .stdin(Stdio::null())
        .stdout(Stdio::piped())
        .stderr(Stdio::piped());
    if let Some(path) = path_de_ordenes(path, casa.as_deref()) {
        orden.env("PATH", path);
    }
    orden.current_dir(
        casa.filter(|c| c.is_dir())
            .unwrap_or_else(std::env::temp_dir),
    );
    std::os::unix::process::CommandExt::process_group(&mut orden, 0);
    orden
}

/// `execvp` da `PermissionDenied`, y no `NotFound`, si alguna carpeta del `PATH` no se puede recorrer: el programa
/// solo está si se ve en alguna.
fn error_al_lanzar(e: &std::io::Error, programa: &str, orden: &Command) -> ErrorEjecutar {
    let esta = || {
        let path = orden
            .get_envs()
            .find(|(nombre, _)| *nombre == "PATH")
            .and_then(|(_, valor)| valor.map(OsString::from))
            .or_else(|| std::env::var_os("PATH"));
        programa.contains('/')
            || path.is_some_and(|p| std::env::split_paths(&p).any(|c| c.join(programa).is_file()))
    };
    match e.kind() {
        ErrorKind::NotFound => ErrorEjecutar::NoEncontrado,
        ErrorKind::PermissionDenied if !esta() => ErrorEjecutar::NoEncontrado,
        _ => ErrorEjecutar::Io(e.to_string()),
    }
}

#[derive(Default)]
struct Tubo {
    leido: Vec<u8>,
    enorme: bool,
    fin: bool,
}

/// Lee un tubo en otro hilo y guarda como mucho [`MAX_SALIDA`].
fn leer_aparte(mut tubo: impl Read + Send + 'static) -> Arc<Mutex<Tubo>> {
    let compartido: Arc<Mutex<Tubo>> = Default::default();
    let destino = compartido.clone();
    std::thread::spawn(move || {
        let mut trozo = [0u8; 8192];
        loop {
            match tubo.read(&mut trozo) {
                Ok(0) => break,
                Err(e) if e.kind() == ErrorKind::Interrupted => {}
                Err(_) => break,
                Ok(n) => {
                    let mut t = bloquear(&destino);
                    if t.leido.len() + n > MAX_SALIDA {
                        t.enorme = true;
                        break;
                    }
                    t.leido.extend_from_slice(&trozo[..n]);
                }
            }
        }
        bloquear(&destino).fin = true;
    });
    compartido
}

fn texto(tubo: &Mutex<Tubo>) -> String {
    String::from_utf8_lossy(&bloquear(tubo).leido).into_owned()
}

impl EjecutorSistema {
    /// Para todas las órdenes en marcha, también las de otros hilos, y no deja lanzar más. La llama el binario al
    /// cerrarse la ventana: si no, una orden colgada sigue viva, huérfana.
    pub fn cerrar(&self) {
        let mut vivos = bloquear(&self.vivos);
        vivos.cerrado = true;
        for &pid in vivos.grupos.values() {
            parar_grupo(pid);
        }
    }

    fn cerrado(&self) -> bool {
        bloquear(&self.vivos).cerrado
    }
}

impl Ejecutor for EjecutorSistema {
    fn ejecutar(
        &self,
        programa: &str,
        args: &[&str],
        plazo: Duration,
    ) -> Result<Salida, ErrorEjecutar> {
        let mut orden = preparar(
            programa,
            args,
            std::env::var_os("HOME").map(PathBuf::from),
            std::env::var_os("PATH"),
        );
        // Con el candado puesto al lanzar: `cerrar` o ve este hijo o aquí se ve `cerrado`.
        let (mut hijo, id) = {
            let mut vivos = bloquear(&self.vivos);
            if vivos.cerrado {
                return Err(ErrorEjecutar::Cerrado);
            }
            let hijo = orden
                .spawn()
                .map_err(|e| error_al_lanzar(&e, programa, &orden))?;
            vivos.siguiente += 1;
            let id = vivos.siguiente;
            vivos.grupos.insert(id, hijo.id());
            (hijo, id)
        };
        let pid = hijo.id();
        let stdout = leer_aparte(hijo.stdout.take().expect("stdout con pipe"));
        let stderr = leer_aparte(hijo.stderr.take().expect("stderr con pipe"));
        let enorme = || bloquear(&stdout).enorme || bloquear(&stderr).enorme;
        let limite = Instant::now() + plazo;
        let estado = loop {
            match hijo.try_wait() {
                Ok(Some(estado)) => break Ok(estado),
                Ok(None) if enorme() => break Err(ErrorEjecutar::SalidaEnorme),
                Ok(None) if Instant::now() >= limite => break Err(ErrorEjecutar::Plazo(plazo)),
                Ok(None) => std::thread::sleep(PASO_ESPERA),
                Err(e) => break Err(ErrorEjecutar::Io(e.to_string())),
            }
        };
        if estado.is_err() {
            parar_grupo(pid);
            let _ = hijo.kill();
            let _ = hijo.wait();
        } else {
            let abiertos = || !bloquear(&stdout).fin || !bloquear(&stderr).fin;
            let limite = Instant::now() + ESPERA_TUBOS;
            while abiertos() && Instant::now() < limite && !self.cerrado() {
                std::thread::sleep(PASO_ESPERA);
            }
            // Lo que siga con los tubos abiertos es un resto de la orden: se para.
            if abiertos() {
                parar_grupo(pid);
            }
        }
        bloquear(&self.vivos).grupos.remove(&id);
        if self.cerrado() {
            return Err(ErrorEjecutar::Cerrado);
        }
        let estado = estado?;
        if enorme() {
            return Err(ErrorEjecutar::SalidaEnorme);
        }
        Ok(Salida {
            codigo: estado.code(),
            stdout: texto(&stdout),
            stderr: texto(&stderr),
        })
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    const LARGO: Duration = Duration::from_secs(60);

    fn sh(e: &EjecutorSistema, guion: &str, plazo: Duration) -> Result<Salida, ErrorEjecutar> {
        e.ejecutar("sh", &["-c", guion], plazo)
    }

    /// Espera a que el proceso desaparezca (o quede zombi, a falta de que lo recoja su padre).
    fn muerto(pid: &str) -> bool {
        let limite = Instant::now() + Duration::from_secs(5);
        while Instant::now() < limite {
            match std::fs::read_to_string(format!("/proc/{}/stat", pid.trim())) {
                Err(_) => return true,
                Ok(s) if s.rsplit(") ").next().is_some_and(|r| r.starts_with('Z')) => return true,
                Ok(_) => std::thread::sleep(PASO_ESPERA),
            }
        }
        false
    }

    /// Lo que un guion escribió en `ruta`, esperando a que acabe la línea.
    fn anotado(ruta: &Path) -> String {
        let limite = Instant::now() + Duration::from_secs(10);
        loop {
            let texto = std::fs::read_to_string(ruta).unwrap_or_default();
            if texto.ends_with('\n') {
                return texto;
            }
            assert!(Instant::now() < limite, "el guion no escribió su pid");
            std::thread::sleep(PASO_ESPERA);
        }
    }

    #[test]
    fn captura_salida_y_codigo() {
        let s = sh(
            &Default::default(),
            "echo hola; echo mal >&2; exit 3",
            LARGO,
        )
        .unwrap();
        assert_eq!(s.codigo, Some(3));
        assert_eq!(s.stdout, "hola\n");
        assert_eq!(s.stderr, "mal\n");
        assert!(!s.exito());
    }

    #[test]
    fn programa_inexistente_da_no_encontrado() {
        let r = EjecutorSistema::default().ejecutar("gvig-que-no-existe", &[], LARGO);
        assert_eq!(r, Err(ErrorEjecutar::NoEncontrado));
    }

    #[test]
    fn una_carpeta_del_path_sin_permiso_no_tapa_que_el_programa_falta() {
        use std::os::unix::fs::PermissionsExt;
        let dir = tempfile::tempdir().unwrap();
        let cerrada = dir.path().join("cerrada");
        std::fs::create_dir(&cerrada).unwrap();
        std::fs::write(dir.path().join("sin-permiso"), "").unwrap();
        let modo = |m| std::fs::set_permissions(&cerrada, std::fs::Permissions::from_mode(m));
        modo(0o000).unwrap();
        let path = std::env::join_paths([cerrada.as_path(), dir.path()]).unwrap();
        let lanzar = |programa: &str| {
            let mut orden = preparar(programa, &[], None, Some(path.clone()));
            let error = orden.spawn().expect_err("no se puede lanzar");
            error_al_lanzar(&error, programa, &orden)
        };
        let falta = lanzar("gvig-que-no-existe");
        let esta = lanzar("sin-permiso");
        modo(0o700).unwrap();
        assert_eq!(falta, ErrorEjecutar::NoEncontrado);
        assert!(matches!(esta, ErrorEjecutar::Io(_)), "{esta:?}");
    }

    #[test]
    fn al_vencer_el_plazo_mata_tambien_a_los_nietos() {
        let dir = tempfile::tempdir().unwrap();
        let ruta = dir.path().join("pid");
        let guion = format!("sleep 60 & echo $! > '{}'; wait", ruta.display());
        let plazo = Duration::from_secs(5);
        let antes = Instant::now();
        let r = sh(&Default::default(), &guion, plazo);
        assert_eq!(r, Err(ErrorEjecutar::Plazo(plazo)));
        assert!(antes.elapsed() < Duration::from_secs(20));
        assert!(muerto(&anotado(&ruta)), "el nieto sigue vivo");
    }

    #[test]
    fn un_nieto_con_los_tubos_abiertos_no_bloquea_y_se_para() {
        let antes = Instant::now();
        let s = sh(&Default::default(), "sleep 60 & echo $!", LARGO).unwrap();
        assert!(s.exito());
        assert!(antes.elapsed() < Duration::from_secs(20));
        assert!(muerto(&s.stdout), "el nieto sigue vivo");
    }

    #[test]
    fn cerrar_para_la_orden_de_otro_hilo_y_no_deja_lanzar_mas() {
        let dir = tempfile::tempdir().unwrap();
        let ruta = dir.path().join("pid");
        let guion = format!("sleep 60 & echo $! > '{}'; wait", ruta.display());
        let ejecutor = EjecutorSistema::default();
        let copia = ejecutor.clone();
        let hilo = std::thread::spawn(move || sh(&copia, &guion, LARGO));
        let pid = anotado(&ruta);
        let antes = Instant::now();
        ejecutor.cerrar();
        assert_eq!(hilo.join().unwrap(), Err(ErrorEjecutar::Cerrado));
        assert!(antes.elapsed() < Duration::from_secs(20));
        assert!(muerto(&pid), "el nieto sigue vivo");
        assert_eq!(sh(&ejecutor, "true", LARGO), Err(ErrorEjecutar::Cerrado));
    }

    #[test]
    fn una_salida_enorme_para_la_orden() {
        let antes = Instant::now();
        let r = sh(&Default::default(), "exec yes", LARGO);
        assert_eq!(r, Err(ErrorEjecutar::SalidaEnorme));
        assert!(antes.elapsed() < Duration::from_secs(30));
    }

    #[test]
    fn la_orden_no_hereda_el_ld_library_path_y_sale_de_la_casa() {
        let casa = tempfile::tempdir().unwrap();
        let orden = preparar(
            "sh",
            &[],
            Some(casa.path().to_owned()),
            Some("/usr/bin".into()),
        );
        let entorno: HashMap<_, _> = orden.get_envs().collect();
        assert_eq!(
            entorno.get(std::ffi::OsStr::new("LD_LIBRARY_PATH")),
            Some(&None),
            "se quita del entorno heredado"
        );
        let local = casa.path().join(".local/bin");
        let path = std::env::join_paths([Path::new("/usr/bin"), &local]).unwrap();
        assert_eq!(
            entorno.get(std::ffi::OsStr::new("PATH")),
            Some(&Some(path.as_os_str()))
        );
        assert_eq!(orden.get_current_dir(), Some(casa.path()));
    }

    #[test]
    fn el_path_no_se_repite_ni_se_inventa() {
        let casa = Path::new("/casa/gv");
        let con: OsString = "/casa/gv/.local/bin:/usr/bin".into();
        assert_eq!(path_de_ordenes(Some(con.clone()), Some(casa)), Some(con));
        assert_eq!(path_de_ordenes(None, Some(casa)), None);
    }
}
