//! La marca de «primera pantalla pintada» puesta por el arranque de verdad (`gvig_instalador::lanzamiento`). Abre una ventana:
//! solo corre con `GVIG_VENTANA=1`, mejor sobre un compositor sin pantalla. freya-testing no pasa por los avisos de
//! presentación, así que no sirve para esto.

use std::thread;
use std::time::{Duration, Instant};

use freya::prelude::launch;
use gvig_instalador::sin_gpu::Guardia;

fn main() {
    if std::env::var_os("GVIG_VENTANA").is_none() {
        println!("omitido: la ventana de verdad solo se abre con GVIG_VENTANA=1");
        return;
    }
    let guardia = Guardia::nueva();
    let vigilada = guardia.clone();
    thread::spawn(move || {
        let inicio = Instant::now();
        while !vigilada.pintada() {
            if inicio.elapsed() > Duration::from_secs(30) {
                eprintln!("FALLO: 30 s sin marca de primera pantalla pintada");
                std::process::exit(1);
            }
            thread::sleep(Duration::from_millis(50));
        }
        println!("ok: primera pantalla pintada");
        // Salir con el hilo de la ventana a medio pintar lo tira: se deja que se quede quieto.
        thread::sleep(Duration::from_secs(2));
        std::process::exit(0);
    });
    launch(gvig_instalador::lanzamiento(&guardia));
    eprintln!("FALLO: la ventana se cerró sin marca");
    std::process::exit(1);
}
