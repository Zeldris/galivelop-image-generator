//! Binario `galivelop-image-generator`: abre la ventana del Instalador.
// Sin consola extra en Windows en release.
#![cfg_attr(not(debug_assertions), windows_subsystem = "windows")]

use freya::prelude::launch;
use gvig_instalador::sin_gpu::{self, Guardia};
use gvig_instalador::textos::Idioma;

fn main() {
    // Antes de `launch`: Freya busca la GPU dentro y, si nada abre la ventana, entra en pánico.
    let guardia = Guardia::nueva();
    let texto = sin_gpu::mensaje(Idioma::del_sistema());
    guardia.instalar(move || sin_gpu::avisar_y_salir(&texto));
    launch(gvig_instalador::lanzamiento(&guardia));
}
