//! La ventana: cabecera, idiomas, tipografías y órdenes fuera de su hilo.

use std::thread;
use std::time::Duration;

use freya::prelude::*;
use freya_testing::prelude::*;
use gvig_instalador::ordenes::use_ocupado;
use gvig_instalador::textos::{EN, ES, Idioma};
use gvig_instalador::{Entorno, app_con, tema};

fn textos_en(prueba: &TestingRunner) -> Vec<String> {
    prueba.find_many(|_, elemento| Label::try_downcast(elemento).map(|l| l.text.to_string()))
}

#[test]
fn la_cabecera_lleva_el_nombre_y_los_dos_idiomas() {
    let entorno = Entorno {
        idioma: Idioma::Es,
        sigue_tema: false,
    };
    let mut prueba = launch_test(app_con(entorno));
    prueba.sync_and_update();
    assert_eq!(textos_en(&prueba), ["GALIVELOP IG", "ES", "EN"]);
}

#[test]
fn pulsar_en_cambia_el_idioma_y_la_opcion_activa() {
    /// El nombre del grupo de idiomas y el de la opción activa.
    fn leer(prueba: &TestingRunner) -> (Vec<String>, Vec<String>) {
        let nombres = |rol: AccessibilityRole, activa: bool| {
            prueba.find_many(|_, elemento| {
                let datos = elemento.accessibility();
                let nodo = &datos.builder;
                (nodo.role() == rol && (!activa || nodo.is_selected() == Some(true)))
                    .then(|| nodo.label().map(str::to_string))
                    .flatten()
            })
        };
        (
            nombres(AccessibilityRole::Group, false),
            nombres(AccessibilityRole::Button, true),
        )
    }
    let entorno = Entorno {
        idioma: Idioma::Es,
        sigue_tema: false,
    };
    let mut prueba = launch_test(app_con(entorno));
    prueba.sync_and_update();
    assert_eq!(
        leer(&prueba),
        (vec!["Idioma".to_string()], vec!["Español".to_string()])
    );

    let en = prueba
        .find(|nodo, elemento| {
            Label::try_downcast(elemento)
                .filter(|l| l.text == "EN")
                .map(|_| nodo.layout().area.center())
        })
        .expect("no hay botón EN");
    prueba.click_cursor((f64::from(en.x), f64::from(en.y)));
    prueba.sync_and_update();
    assert_eq!(
        leer(&prueba),
        (vec!["Language".to_string()], vec!["English".to_string()])
    );
}

#[test]
fn los_dos_idiomas_traen_todos_los_textos_y_el_ingles_traducido() {
    let (es, en) = (ES.todos(), EN.todos());
    assert_eq!(es.len(), en.len());
    for ((clave, es), (_, en)) in es.into_iter().zip(en) {
        assert!(
            !es.trim().is_empty() && !en.trim().is_empty(),
            "{clave} vacío"
        );
        assert!(
            !es.contains('!') && !en.contains('!'),
            "{clave}: exclamación"
        );
        // Los nombres de los idiomas se escriben igual.
        if !["cabecera.idioma_es", "cabecera.idioma_en"].contains(&clave.as_str()) {
            assert_ne!(es, en, "{clave} sin traducir");
        }
    }
}

/// Con las tipografías cargadas por el componente raíz, cada familia mide distinto que una que no existe.
#[test]
fn la_aplicacion_carga_las_tipografias_al_arrancar() {
    fn con_la_aplicacion() -> impl IntoElement {
        [
            tema::FUENTE_TITULO,
            tema::FUENTE_CUERPO,
            tema::FUENTE_DATOS,
            "GVIG no existe",
        ]
        .into_iter()
        .fold(rect(), |caja, familia| {
            caja.child(
                label()
                    .text("GALIVELOP IG 0123456789 iiii")
                    .font_family(familia)
                    .font_size(48.),
            )
        })
        .child(app_con(Entorno {
            idioma: Idioma::Es,
            sigue_tema: false,
        })())
    }
    let mut prueba = launch_test(con_la_aplicacion);
    prueba.sync_and_update();
    let anchos = prueba.find_many(|nodo, elemento| {
        Label::try_downcast(elemento).map(|_| nodo.layout().area.width())
    });
    for (i, familia) in ["título", "cuerpo", "datos"].into_iter().enumerate() {
        assert!(
            (anchos[i] - anchos[3]).abs() > 1.0,
            "la tipografía de {familia} no está cargada: {anchos:?}"
        );
    }
}

#[test]
fn una_orden_corre_fuera_y_vuelve_y_mientras_no_entra_otra() {
    fn app() -> impl IntoElement {
        let ocupado = use_ocupado::<u8>();
        let mut vueltas = use_state(Vec::<u8>::new);
        use_hook(move || {
            // El de la ventana es el que monta la pantalla.
            let ventana = thread::current().id();
            for cual in [1, 2] {
                ocupado.lanzar(
                    cual,
                    move || (cual, thread::current().id()),
                    move |(r, hilo)| {
                        assert_ne!(hilo, ventana, "la orden corrió en el hilo de la ventana");
                        vueltas.write().push(r);
                    },
                );
            }
        });
        label().text(format!("{:?} {:?}", ocupado.en_curso(), vueltas.read()))
    }
    let mut prueba = launch_test(app);
    for _ in 0..200 {
        prueba.sync_and_update();
        if textos_en(&prueba) == ["None [1]"] {
            return;
        }
        thread::sleep(Duration::from_millis(10));
    }
    panic!("la orden no volvió sola: {:?}", textos_en(&prueba));
}
