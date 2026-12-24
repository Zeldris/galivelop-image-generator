//! La interfaz del Instalador de Galivelop IG en Freya, sobre el núcleo (`gvig-nucleo`). De momento, la cabecera
//! sobre el papel cuadriculado.

use freya::prelude::*;

pub mod boton;
mod cabecera;
pub mod ordenes;
pub mod sin_gpu;
pub mod tema;
#[cfg(target_os = "linux")]
pub mod tema_linux;
pub mod textos;

pub use ordenes::Entorno;

/// Componente raíz de la ventana, sobre el `entorno` que se le dé.
pub fn app_con(entorno: Entorno) -> impl Fn() -> Element + 'static {
    move || {
        use_provide_context(|| entorno.clone());
        // Aquí y no en el arranque: así el test monta lo mismo que carga las tipografías.
        use_hook(|| {
            for (familia, datos) in tema::FUENTES {
                Platform::get().load_font(familia, datos);
            }
        });
        #[cfg(target_os = "linux")]
        if entorno.sigue_tema {
            tema_linux::seguir();
        }
        // El idioma parte del sistema y se cambia en la cabecera; no se guarda.
        let inicial = entorno.idioma;
        let idioma = use_state(move || inicial);
        let paleta = tema::paleta_del_sistema();
        rect()
            .expanded()
            .background(tema::papel(paleta))
            .color(paleta.tinta)
            .font_family(tema::FUENTE_CUERPO)
            .font_size(tema::TAM_CUERPO)
            .child(cabecera::Cabecera { idioma })
            .into()
    }
}

/// El ancho mínimo de la ventana.
pub const ANCHO_MINIMO: f64 = 400.0;
/// El alto mínimo de la ventana.
pub const ALTO_MINIMO: f64 = 360.0;

/// El nombre del `.desktop` de la entrada de menú (el del binario): KDE Wayland saca de él el icono de la ventana.
const APP_ID: &str = "galivelop-image-generator";

/// La ventana principal, con su tamaño de diseño y el icono de la aplicación (`docs/icono.svg` rasterizado con
/// `rsvg-convert -w 256 -h 256`).
pub fn ventana() -> WindowConfig {
    WindowConfig::new(app_con(Entorno::del_sistema()))
        .with_title(textos::PRODUCTO)
        .with_size(tema::ANCHO_VENTANA, tema::ALTO_VENTANA)
        .with_min_size(ANCHO_MINIMO, ALTO_MINIMO)
        .with_app_id(APP_ID)
        // El de X11; Wayland no deja ponerlo.
        .with_icon(LaunchConfig::window_icon(include_bytes!(
            "../iconos/icon.png"
        )))
}

/// El arranque: la ventana principal, con la tipografía del cuerpo por defecto, y la `guardia` pendiente de su
/// primera pantalla pintada.
pub fn lanzamiento(guardia: &sin_gpu::Guardia) -> LaunchConfig {
    let config = LaunchConfig::new()
        .with_default_font(tema::FUENTE_CUERPO)
        .with_window(ventana());
    sin_gpu::vigilar(config, guardia)
}

#[cfg(test)]
mod tests {
    #[test]
    fn la_ventana_lleva_el_icono_y_el_nombre_de_su_entrada_de_menu() {
        // `WindowConfig` no deja leer sus campos: solo su `Debug`.
        let ventana = format!("{:?}", super::ventana());
        assert!(
            ventana.contains(r#"app_id: Some("galivelop-image-generator")"#),
            "{ventana}"
        );
        assert!(ventana.contains("icon: Some("), "sin icono de ventana");
    }
}
