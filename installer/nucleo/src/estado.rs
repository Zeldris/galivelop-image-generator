//! El estado de la instalación: de `gvig --json app status` y, sin la app, de la última release de GitHub.

use std::fmt;
use std::time::Duration;

use serde_json::Value;

use crate::ejecutor::{Ejecutor, ErrorEjecutar, Salida};
use crate::version;

/// La misma consulta que `API_LATEST` en `gvig/appinstall.py`.
const API_ULTIMA: &str =
    "https://api.github.com/repos/Zeldris/galivelop-image-generator/releases/latest";
/// Los nombres de la orden: `gimg` es el de antes de la 0.15.0.
const ORDENES: [&str; 2] = ["gvig", "gimg"];
/// `app status` consulta GitHub, con 30 s por operación de red.
const PLAZO_ORDEN: Duration = Duration::from_secs(90);
const PLAZO_RED: Duration = Duration::from_secs(40);
/// Lo que se guarda como mucho del motivo que da un programa.
const MAX_MOTIVO: usize = 600;

#[derive(Clone, Debug, PartialEq, Eq)]
pub struct Instalada {
    pub version: String,
    pub desde: Option<String>,
}

/// Por qué no se sabe cuál es la versión publicada.
#[derive(Clone, Debug, PartialEq, Eq)]
pub enum ErrorPublicada {
    /// La app instalada no la dio (`published: null`: sin red, límite de GitHub o release rota).
    SinDatoDeLaApp,
    /// No hay `curl` ni `wget`.
    SinDescargador,
    SinRed(String),
    LimiteDeGithub,
    SinRelease,
    Http(u16),
    RespuestaInvalida(String),
    Ejecutar(ErrorEjecutar),
}

impl fmt::Display for ErrorPublicada {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            Self::SinDatoDeLaApp => write!(f, "la aplicación no pudo consultar la release"),
            Self::SinDescargador => write!(f, "falta curl (o wget)"),
            Self::SinRed(d) => write!(f, "no se pudo consultar GitHub: {d}"),
            Self::LimiteDeGithub => write!(f, "GitHub rechazó la consulta (límite de uso)"),
            Self::SinRelease => write!(f, "no hay ninguna release publicada"),
            Self::Http(c) => write!(f, "GitHub respondió {c}"),
            Self::RespuestaInvalida(d) => write!(f, "la respuesta de GitHub no es válida: {d}"),
            Self::Ejecutar(e) => write!(f, "{e}"),
        }
    }
}

#[derive(Clone, Debug, PartialEq, Eq)]
pub struct Estado {
    /// La orden que contestó; `None` si no hay ninguna.
    pub orden: Option<&'static str>,
    /// `None` si no hay una instalación desde release (puede haber orden: la de un clon).
    pub instalada: Option<Instalada>,
    pub publicada: Result<String, ErrorPublicada>,
}

impl Estado {
    /// Se calcula aquí, por orden de versiones, y no con el `upToDate` de la app, que compara por igualdad.
    pub fn al_dia(&self) -> Option<bool> {
        version::al_dia(
            &self.instalada.as_ref()?.version,
            self.publicada.as_ref().ok()?,
        )
    }
}

/// La orden está pero no dio su estado.
#[derive(Clone, Debug, PartialEq, Eq)]
pub enum ErrorEstado {
    Ejecutar {
        orden: &'static str,
        error: ErrorEjecutar,
    },
    Fallo {
        orden: &'static str,
        codigo: Option<i32>,
        motivo: String,
    },
    RespuestaInvalida {
        orden: &'static str,
        detalle: String,
    },
}

impl fmt::Display for ErrorEstado {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            Self::Ejecutar { orden, error } => write!(f, "{orden}: {error}"),
            Self::Fallo {
                orden,
                codigo: Some(c),
                motivo,
            } => write!(f, "{orden} falló ({c}): {motivo}"),
            Self::Fallo { orden, motivo, .. } => write!(f, "{orden} se interrumpió: {motivo}"),
            Self::RespuestaInvalida { orden, detalle } => {
                write!(f, "la respuesta de {orden} no es válida: {detalle}")
            }
        }
    }
}

impl std::error::Error for ErrorEstado {}

/// El final de lo que escribió un programa al fallar.
fn motivo(salida: &Salida) -> String {
    let texto = match salida.stderr.trim() {
        "" => salida.stdout.trim(),
        t => t,
    };
    let sobran = texto.chars().count().saturating_sub(MAX_MOTIVO);
    texto.chars().skip(sobran).collect()
}

/// El estado de la instalación. Es un error solo si la orden está y no contesta bien; sin versión publicada, el motivo
/// va en [`Estado::publicada`].
pub fn leer_estado(ejecutor: &dyn Ejecutor) -> Result<Estado, ErrorEstado> {
    for orden in ORDENES {
        let salida = match ejecutor.ejecutar(orden, &["--json", "app", "status"], PLAZO_ORDEN) {
            Ok(salida) => salida,
            Err(ErrorEjecutar::NoEncontrado) => continue,
            Err(error) => return Err(ErrorEstado::Ejecutar { orden, error }),
        };
        if !salida.exito() {
            return Err(ErrorEstado::Fallo {
                orden,
                codigo: salida.codigo,
                motivo: motivo(&salida),
            });
        }
        return interpretar(orden, &salida.stdout)
            .map_err(|detalle| ErrorEstado::RespuestaInvalida { orden, detalle });
    }
    Ok(Estado {
        orden: None,
        instalada: None,
        publicada: publicada(ejecutor),
    })
}

fn interpretar(orden: &'static str, json: &str) -> Result<Estado, String> {
    let doc: Value = serde_json::from_str(json).map_err(|e| e.to_string())?;
    let hay = doc
        .get("installed")
        .and_then(Value::as_bool)
        .ok_or("falta «installed»")?;
    let texto = |clave: &str| match doc.get(clave) {
        None | Some(Value::Null) => Ok(None),
        Some(Value::String(s)) => Ok(Some(s.as_str())),
        Some(_) => Err(format!("«{clave}» no es un texto")),
    };
    let numero = |clave: &str| match texto(clave)? {
        None => Ok(None),
        Some(v) => version::normalizar(v)
            .map(Some)
            .ok_or(format!("«{clave}» no es una versión")),
    };
    let instalada = if hay {
        Some(Instalada {
            version: numero("version")?.ok_or("instalada sin «version»")?,
            desde: texto("installedAt")?.map(str::to_string),
        })
    } else {
        None
    };
    Ok(Estado {
        orden: Some(orden),
        instalada,
        publicada: numero("published")?.ok_or(ErrorPublicada::SinDatoDeLaApp),
    })
}

/// La versión de la última release, con `curl` o `wget`, que ya pide `install.sh`.
fn publicada(ejecutor: &dyn Ejecutor) -> Result<String, ErrorPublicada> {
    // El código HTTP va en la última línea de la salida.
    let curl = [
        "-sS",
        "-L",
        "--proto",
        "=https",
        "--tlsv1.2",
        "--max-time",
        "30",
        "-A",
        "gvig",
        "-w",
        "\n%{http_code}",
        API_ULTIMA,
    ];
    match ejecutor.ejecutar("curl", &curl, PLAZO_RED) {
        Ok(salida) => {
            if !salida.exito() {
                return Err(ErrorPublicada::SinRed(motivo(&salida)));
            }
            let (cuerpo, codigo) = salida
                .stdout
                .rsplit_once('\n')
                .and_then(|(c, n)| Some((c, n.trim().parse::<u16>().ok()?)))
                .ok_or_else(|| ErrorPublicada::RespuestaInvalida("sin código HTTP".into()))?;
            match codigo {
                200 => etiqueta(cuerpo),
                c => Err(error_http(c)),
            }
        }
        Err(ErrorEjecutar::NoEncontrado) => publicada_con_wget(ejecutor),
        Err(e) => Err(ErrorPublicada::Ejecutar(e)),
    }
}

fn publicada_con_wget(ejecutor: &dyn Ejecutor) -> Result<String, ErrorPublicada> {
    // `-S` escribe las cabeceras en la salida de errores: de ahí el código.
    let wget = [
        "-nv",
        "-S",
        "--https-only",
        "--timeout=30",
        "--tries=1",
        "-U",
        "gvig",
        "-O",
        "-",
        API_ULTIMA,
    ];
    let salida = match ejecutor.ejecutar("wget", &wget, PLAZO_RED) {
        Ok(salida) => salida,
        Err(ErrorEjecutar::NoEncontrado) => return Err(ErrorPublicada::SinDescargador),
        Err(e) => return Err(ErrorPublicada::Ejecutar(e)),
    };
    if salida.exito() {
        return etiqueta(&salida.stdout);
    }
    let codigo = salida
        .stderr
        .lines()
        .filter_map(|l| l.trim().strip_prefix("HTTP/"))
        .filter_map(|l| l.split_whitespace().nth(1)?.parse::<u16>().ok())
        .next_back();
    match codigo {
        Some(c) if c >= 400 => Err(error_http(c)),
        _ => Err(ErrorPublicada::SinRed(motivo(&salida))),
    }
}

fn error_http(codigo: u16) -> ErrorPublicada {
    match codigo {
        // GitHub contesta a un límite agotado con cualquiera de los dos.
        403 | 429 => ErrorPublicada::LimiteDeGithub,
        404 => ErrorPublicada::SinRelease,
        c => ErrorPublicada::Http(c),
    }
}

fn etiqueta(cuerpo: &str) -> Result<String, ErrorPublicada> {
    let invalida = |d: String| ErrorPublicada::RespuestaInvalida(d);
    let doc: Value = serde_json::from_str(cuerpo).map_err(|e| invalida(e.to_string()))?;
    let tag = doc
        .get("tag_name")
        .and_then(Value::as_str)
        .ok_or_else(|| invalida("falta «tag_name»".into()))?;
    version::normalizar(tag).ok_or_else(|| invalida("«tag_name» no es una versión".into()))
}

#[cfg(test)]
mod tests {
    use std::cell::RefCell;

    use super::*;

    type Respuesta = Result<Salida, ErrorEjecutar>;

    /// Contesta por nombre de programa; lo que no está en la lista, `NoEncontrado`. Apunta lo que se lanzó.
    #[derive(Default)]
    struct Falso {
        respuestas: Vec<(&'static str, Respuesta)>,
        lanzadas: RefCell<Vec<String>>,
    }

    impl Ejecutor for Falso {
        fn ejecutar(&self, programa: &str, args: &[&str], _: Duration) -> Respuesta {
            self.lanzadas
                .borrow_mut()
                .push(format!("{programa} {}", args.join(" ")));
            self.respuestas
                .iter()
                .find(|(p, _)| *p == programa)
                .map_or(Err(ErrorEjecutar::NoEncontrado), |(_, r)| r.clone())
        }
    }

    fn falso(respuestas: Vec<(&'static str, Respuesta)>) -> Falso {
        Falso {
            respuestas,
            ..Default::default()
        }
    }

    fn salida(codigo: i32, stdout: &str, stderr: &str) -> Respuesta {
        Ok(Salida {
            codigo: Some(codigo),
            stdout: stdout.into(),
            stderr: stderr.into(),
        })
    }

    fn app(json: &str) -> Falso {
        falso(vec![("gvig", salida(0, json, ""))])
    }

    #[test]
    fn instalada_y_publicada_salen_de_la_app() {
        let f = app(
            r#"{"installed": true, "version": "0.15.0", "installedAt": "2026-12-23",
                        "published": "0.16.0", "upToDate": false}"#,
        );
        let e = leer_estado(&f).unwrap();
        assert_eq!(e.orden, Some("gvig"));
        assert_eq!(
            e.instalada,
            Some(Instalada {
                version: "0.15.0".into(),
                desde: Some("2026-12-23".into())
            })
        );
        assert_eq!(e.publicada, Ok("0.16.0".into()));
        assert_eq!(e.al_dia(), Some(false));
        assert_eq!(*f.lanzadas.borrow(), ["gvig --json app status"]);
    }

    #[test]
    fn mas_nueva_que_la_publicada_esta_al_dia_aunque_la_app_diga_que_no() {
        let f = app(
            r#"{"installed": true, "version": "0.16.0", "published": "0.15.0", "upToDate": false}"#,
        );
        assert_eq!(leer_estado(&f).unwrap().al_dia(), Some(true));
    }

    #[test]
    fn sin_red_la_app_no_da_la_publicada() {
        let f = app(
            r#"{"installed": true, "version": "0.16.0", "installedAt": null,
                        "published": null, "upToDate": null}"#,
        );
        let e = leer_estado(&f).unwrap();
        assert_eq!(e.publicada, Err(ErrorPublicada::SinDatoDeLaApp));
        assert_eq!(e.al_dia(), None);
    }

    #[test]
    fn la_orden_de_un_clon_contesta_que_no_hay_instalacion() {
        let f = app(r#"{"installed": false, "version": null, "published": "0.16.0"}"#);
        let e = leer_estado(&f).unwrap();
        assert_eq!(
            (e.orden, e.instalada.clone(), e.al_dia()),
            (Some("gvig"), None, None)
        );
    }

    #[test]
    fn sin_gvig_se_prueba_el_nombre_antiguo() {
        let f = falso(vec![(
            "gimg",
            salida(
                0,
                r#"{"installed": true, "version": "0.14.0", "published": null}"#,
                "",
            ),
        )]);
        assert_eq!(leer_estado(&f).unwrap().orden, Some("gimg"));
        assert_eq!(f.lanzadas.borrow().len(), 2);
    }

    #[test]
    fn una_orden_que_falla_lleva_su_motivo_y_no_se_prueba_otra() {
        let f = falso(vec![("gvig", salida(1, "", "No module named gvig\n"))]);
        let error = leer_estado(&f).unwrap_err();
        assert_eq!(
            error,
            ErrorEstado::Fallo {
                orden: "gvig",
                codigo: Some(1),
                motivo: "No module named gvig".into()
            }
        );
        assert_eq!(error.to_string(), "gvig falló (1): No module named gvig");
        assert_eq!(f.lanzadas.borrow().len(), 1);
    }

    #[test]
    fn un_motivo_enorme_se_recorta_por_el_principio() {
        let largo = format!("{}fin", "x".repeat(100_000));
        let f = falso(vec![("gvig", salida(1, "", &largo))]);
        let Err(ErrorEstado::Fallo { motivo, .. }) = leer_estado(&f) else {
            panic!("se esperaba un fallo");
        };
        assert_eq!(motivo.len(), MAX_MOTIVO);
        assert!(motivo.ends_with("fin"));
    }

    #[test]
    fn plazo_y_salida_enorme_llegan_como_motivo() {
        for causa in [
            ErrorEjecutar::Plazo(PLAZO_ORDEN),
            ErrorEjecutar::SalidaEnorme,
            ErrorEjecutar::Cerrado,
        ] {
            let f = falso(vec![("gvig", Err(causa.clone()))]);
            assert_eq!(
                leer_estado(&f),
                Err(ErrorEstado::Ejecutar {
                    orden: "gvig",
                    error: causa
                })
            );
        }
    }

    #[test]
    fn una_respuesta_que_no_es_la_esperada_es_un_error() {
        for (json, pista) in [
            ("", "EOF"),
            ("Aviso: no es JSON", "expected"),
            (
                r#"{"error": {"code": "app.x", "message": "mal"}}"#,
                "installed",
            ),
            (r#"{"installed": true}"#, "sin «version»"),
            (r#"{"installed": true, "version": 3}"#, "no es un texto"),
            (
                r#"{"installed": false, "published": "ayer"}"#,
                "no es una versión",
            ),
        ] {
            let Err(ErrorEstado::RespuestaInvalida { detalle, .. }) = leer_estado(&app(json))
            else {
                panic!("se aceptó {json}");
            };
            assert!(detalle.contains(pista), "{json}: {detalle}");
        }
    }

    fn con_curl(respuesta: Respuesta) -> Result<String, ErrorPublicada> {
        let e = leer_estado(&falso(vec![("curl", respuesta)])).unwrap();
        assert_eq!((e.orden, e.instalada.clone()), (None, None));
        e.publicada
    }

    #[test]
    fn sin_la_app_la_publicada_sale_de_la_release_con_v_o_sin_ella() {
        for tag in ["v0.16.0", "0.16.0"] {
            let cuerpo = format!("{{\n \"tag_name\": \"{tag}\"\n}}\n200");
            assert_eq!(con_curl(salida(0, &cuerpo, "")), Ok("0.16.0".into()));
        }
    }

    #[test]
    fn los_fallos_de_la_consulta_llevan_su_motivo() {
        use ErrorPublicada as E;
        let casos = [
            (salida(0, "{}\n403", ""), E::LimiteDeGithub),
            (salida(0, "{}\n429", ""), E::LimiteDeGithub),
            (salida(0, "{}\n404", ""), E::SinRelease),
            (salida(0, "{}\n502", ""), E::Http(502)),
            (
                salida(6, "\n000", "curl: (6) Could not resolve host\n"),
                E::SinRed("curl: (6) Could not resolve host".into()),
            ),
            (
                Err(ErrorEjecutar::Plazo(PLAZO_RED)),
                E::Ejecutar(ErrorEjecutar::Plazo(PLAZO_RED)),
            ),
        ];
        for (respuesta, esperado) in casos {
            assert_eq!(con_curl(respuesta), Err(esperado));
        }
        for cuerpo in [
            "<html>\n200",
            "{}\n200",
            "{\"tag_name\": \"nightly\"}\n200",
            "nada",
        ] {
            assert!(
                matches!(
                    con_curl(salida(0, cuerpo, "")),
                    Err(E::RespuestaInvalida(_))
                ),
                "{cuerpo}"
            );
        }
    }

    #[test]
    fn sin_curl_se_usa_wget() {
        let con_wget = |r: Respuesta| leer_estado(&falso(vec![("wget", r)])).unwrap().publicada;
        assert_eq!(
            con_wget(salida(0, r#"{"tag_name": "v0.16.0"}"#, "")),
            Ok("0.16.0".into())
        );
        assert_eq!(
            con_wget(salida(
                8,
                "",
                "  HTTP/1.1 301 Moved\n  HTTP/1.1 403 rate limit exceeded\n"
            )),
            Err(ErrorPublicada::LimiteDeGithub)
        );
        assert_eq!(
            con_wget(salida(4, "", "unable to resolve host address\n")),
            Err(ErrorPublicada::SinRed(
                "unable to resolve host address".into()
            ))
        );
    }

    #[test]
    fn sin_curl_ni_wget_se_dice() {
        let e = leer_estado(&falso(vec![])).unwrap();
        assert_eq!(e.publicada, Err(ErrorPublicada::SinDescargador));
    }

    /// Prueba de humo contra la orden real, con carpetas propias y la red cortada por un proxy que no existe.
    #[test]
    fn la_orden_real_de_este_repo_contesta_lo_que_se_sabe_leer() {
        let casa = tempfile::tempdir().unwrap();
        let repo = std::path::Path::new(env!("CARGO_MANIFEST_DIR")).join("../..");
        let en_casa = |n: &str| format!("{n}={}", casa.path().display());
        let args = [
            en_casa("HOME"),
            en_casa("GVIG_DATA_HOME"),
            en_casa("GVIG_CONFIG_HOME"),
            format!("PYTHONPATH={}", repo.display()),
            "https_proxy=http://127.0.0.1:9".into(),
            "no_proxy=".into(),
            "python3".into(),
            "-m".into(),
            "gvig".into(),
            "--json".into(),
            "app".into(),
            "status".into(),
        ];
        let args: Vec<&str> = args.iter().map(String::as_str).collect();
        let salida = crate::ejecutor::EjecutorSistema::default()
            .ejecutar("env", &args, PLAZO_ORDEN)
            .unwrap();
        assert!(salida.exito(), "{}", salida.stderr);
        let estado = interpretar("gvig", &salida.stdout).unwrap();
        assert_eq!(estado.instalada, None);
        assert_eq!(estado.publicada, Err(ErrorPublicada::SinDatoDeLaApp));
    }
}
