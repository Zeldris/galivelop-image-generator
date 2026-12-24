//! Los tests de integración en un solo binario: cada binario de test enlaza Freya y Skia enteros.
//!
//! Quedan aparte `ventana.rs`, que va sin arnés porque abre una ventana de verdad, y `sin_gpu.rs`, que cambia el
//! `panic` hook del proceso.

mod marca;
mod pantalla;
