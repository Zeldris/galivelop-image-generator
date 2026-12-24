//! El tema del sistema en Linux. winit 0.30 no lo informa en X11 ni en Wayland, así que Freya deja la
//! ventana siempre en claro; aquí se lee del portal de escritorio con `mundy` y se escribe donde Freya lo guarda.
//! En Windows lo informa winit y este módulo no existe.

use freya::prelude::*;
use futures_lite::StreamExt;
use mundy::{ColorScheme, Interest, Preferences};

/// Qué paleta pide el esquema de color del sistema; sin preferencia, la que ya había.
pub fn tema_de(esquema: ColorScheme) -> Option<PreferredTheme> {
    match esquema {
        ColorScheme::Dark => Some(PreferredTheme::Dark),
        ColorScheme::Light => Some(PreferredTheme::Light),
        ColorScheme::NoPreference => None,
    }
}

/// Sigue el tema del sistema mientras viva el componente que lo llama.
pub fn seguir() {
    use_hook(|| {
        let mut tema = Platform::get().current_window().preferred_theme;
        spawn_in_window(async move {
            let mut cambios = Preferences::stream(Interest::ColorScheme);
            while let Some(preferencias) = cambios.next().await {
                if let Some(nuevo) = tema_de(preferencias.color_scheme) {
                    tema.set(nuevo);
                }
            }
        });
    });
}
