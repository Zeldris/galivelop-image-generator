//! El aviso «sin GPU utilizable»: su texto en cada idioma y que solo sale antes de la primera pantalla pintada. La
//! marca puesta por una ventana de verdad se comprueba en `ventana.rs`.
//!
//! Casos: pánico antes y después de la primera pantalla; presentación sin dibujo; presentación que falla y obliga a
//! rehacer el controlador; controlador rehecho con la ventana ya pintada; pánico en otro hilo (como los de
//! `blocking`) antes de pintar; un segundo pánico después de avisar; idioma desconocido o ausente.

use std::panic;
use std::sync::Arc;
use std::sync::atomic::{AtomicUsize, Ordering};
use std::thread;

use gvig_instalador::sin_gpu::{ENLACE, Fotograma, Guardia, mensaje};
use gvig_instalador::textos::Idioma;

#[test]
fn el_aviso_dice_que_pasa_y_como_seguir_en_cada_idioma() {
    assert_eq!(
        mensaje(Idioma::Es),
        format!(
            "La ventana no se puede abrir. Puede que no haya una GPU utilizable, que su controlador falle o que el sistema no permita crear la ventana.\n\
             Puedes instalar Galivelop IG a mano: {ENLACE}"
        )
    );
    assert_eq!(
        mensaje(Idioma::En),
        format!(
            "The window cannot open. There may be no usable GPU, its driver may be failing, or the system may not allow creating the window.\n\
             You can install Galivelop IG by hand: {ENLACE}"
        )
    );
    assert_eq!(
        ENLACE,
        "https://github.com/Zeldris/galivelop-image-generator#readme"
    );
}

#[test]
fn un_idioma_desconocido_o_ausente_da_el_aviso_en_ingles() {
    for lengua in [None, Some(""), Some("C"), Some("fr-FR"), Some("est")] {
        let aviso = mensaje(Idioma::de(lengua));
        assert!(aviso.starts_with("The window"), "{lengua:?}: {aviso}");
    }
}

#[test]
fn la_pantalla_esta_pintada_al_seguir_tras_presentar_lo_dibujado() {
    let guardia = Guardia::nueva();
    let mut fotograma = Fotograma::nuevo(&guardia);
    fotograma.presentado();
    assert!(!fotograma.cerrado(), "presentar sin dibujar no pinta");
    fotograma.sigue();
    assert!(!guardia.pintada(), "presentar sin dibujar no pinta");
    fotograma.dibujado();
    fotograma.sigue();
    assert!(!guardia.pintada(), "dibujar sin presentar no pinta");
    fotograma.presentado();
    fotograma.sigue();
    assert!(
        !guardia.pintada(),
        "los eventos entre la presentación y el cierre no bastan"
    );
    assert!(fotograma.cerrado(), "queda un fotograma por dar por bueno");
    assert!(!guardia.pintada(), "al cerrar aún puede fallar");
    fotograma.sigue();
    assert!(guardia.pintada(), "seguir tras el cierre pinta");
}

/// El orden de Freya cuando falla la presentación: presentado, cerrado, se rehace el controlador (donde puede entrar
/// en pánico) y, solo si lo consigue, lo anuncia.
#[test]
fn una_presentacion_que_obliga_a_rehacer_el_controlador_no_cuenta() {
    let guardia = Guardia::nueva();
    let mut fotograma = Fotograma::nuevo(&guardia);
    fotograma.dibujado();
    fotograma.presentado();
    fotograma.cerrado();
    assert!(
        !guardia.pintada(),
        "un pánico al rehacer el controlador tiene que dar el aviso"
    );
    fotograma.recuperado();
    fotograma.sigue();
    assert!(!guardia.pintada(), "el fotograma fallido se descarta");

    fotograma.dibujado();
    fotograma.presentado();
    fotograma.cerrado();
    fotograma.sigue();
    assert!(guardia.pintada(), "el controlador nuevo pinta");
    fotograma.recuperado();
    assert!(!guardia.pintada(), "otro controlador, aún sin pintar");
}

/// Un solo test para el `panic` hook, que es del proceso entero. Los pánicos de otros tests van en otros hilos y no
/// avisan.
#[test]
fn el_aviso_solo_sale_con_un_panico_del_hilo_de_la_ventana_antes_de_pintar() {
    let original = panic::take_hook();
    let anteriores = Arc::new(AtomicUsize::new(0));

    // Avisos tras: un pánico en otro hilo, uno en el de la ventana y otro más.
    let sin_pintar = con_hook(&anteriores, false, |avisos| {
        thread::spawn(|| panic!("en otro hilo")).join().unwrap_err();
        let en_otro_hilo = avisos();
        panico();
        let antes_de_pintar = avisos();
        panico();
        [en_otro_hilo, antes_de_pintar, avisos()]
    });
    let ya_pintada = con_hook(&anteriores, true, |avisos| {
        panico();
        avisos()
    });

    panic::set_hook(original);
    assert_eq!(
        sin_pintar,
        [0, 1, 1],
        "en otro hilo no avisa; antes de pintar sí, y una sola vez"
    );
    assert_eq!(ya_pintada, 0, "después de pintar no avisa");
    assert!(
        anteriores.load(Ordering::SeqCst) >= 4,
        "el hook anterior sigue corriendo en cada pánico"
    );
}

/// Pone un hook que cuenta en `anteriores`, instala encima el de una guardia nueva y corre `caso` con la cuenta de
/// sus avisos.
fn con_hook<R>(
    anteriores: &Arc<AtomicUsize>,
    pintada: bool,
    caso: impl FnOnce(&dyn Fn() -> usize) -> R,
) -> R {
    drop(panic::take_hook());
    let cuenta = anteriores.clone();
    panic::set_hook(Box::new(move |_| {
        cuenta.fetch_add(1, Ordering::SeqCst);
    }));
    let avisos = Arc::new(AtomicUsize::new(0));
    let guardia = Guardia::nueva();
    let suma = avisos.clone();
    guardia.instalar(move || {
        suma.fetch_add(1, Ordering::SeqCst);
    });
    if pintada {
        guardia.marcar_pintada();
    }
    caso(&|| avisos.load(Ordering::SeqCst))
}

fn panico() {
    let _ = panic::catch_unwind(|| panic!("de prueba"));
}

/// El binario de verdad, sin pantalla a la que conectarse: Freya entra en pánico antes de pintar. En Windows no se
/// puede forzar así, y su cuadro nativo esperaría a una persona.
#[cfg(target_os = "linux")]
#[test]
fn sin_poder_abrir_la_ventana_el_instalador_sale_con_el_aviso() {
    for (lengua, idioma) in [("es_ES.UTF-8", Idioma::Es), ("fr_FR.UTF-8", Idioma::En)] {
        let salida = std::process::Command::new(env!("CARGO_BIN_EXE_galivelop-image-generator"))
            .env_remove("DISPLAY")
            .env_remove("WAYLAND_DISPLAY")
            .env_remove("WAYLAND_SOCKET")
            .env_remove("LANGUAGE")
            .env_remove("LC_ALL")
            .env_remove("LC_MESSAGES")
            .env("LANG", lengua)
            .output()
            .expect("el binario arranca");
        let error = String::from_utf8_lossy(&salida.stderr);
        assert!(error.contains(&mensaje(idioma)), "{lengua}: {error}");
        assert!(error.contains("event loop"), "dice qué falló: {error}");
        assert_eq!(salida.status.code(), Some(1), "{lengua}: {error}");
    }
}
