//! El aviso «sin GPU utilizable». Freya 0.5.4 prueba Vulkan, OpenGL y su dibujo por software, y entra en
//! pánico si ninguno abre la ventana (`freya-winit`, `drivers/mod.rs`). Un `panic` hook, que corre también antes del
//! aborto de release, da el aviso si todavía no se ha pintado ninguna pantalla.

use std::io::Write;
use std::panic;
use std::sync::Arc;
use std::sync::atomic::{AtomicBool, Ordering};
use std::thread::{self, ThreadId};

use freya::prelude::LaunchConfig;
use freya_winit::plugins::{FreyaPlugin, PluginEvent, PluginHandle};
use freya_winit::renderer::{NativeEvent, NativeWindowEvent, NativeWindowEventAction};

use crate::textos::{Idioma, PRODUCTO, rellenar};

/// Donde se explica cómo instalar Galivelop IG sin el Instalador.
pub const ENLACE: &str = "https://github.com/Zeldris/galivelop-image-generator#readme";

/// El aviso entero en `idioma`.
pub fn mensaje(idioma: Idioma) -> String {
    let textos = &idioma.textos().sin_gpu;
    let a_mano = rellenar(textos.a_mano, &[("enlace", ENLACE)]);
    format!("{}\n{a_mano}", textos.causa)
}

/// La marca de «primera pantalla pintada» y quién puede dar el aviso. Los clones comparten la marca.
#[derive(Clone)]
pub struct Guardia {
    /// El hilo de la ventana: en él busca Freya la GPU y pinta.
    hilo: ThreadId,
    pintada: Arc<AtomicBool>,
    avisada: Arc<AtomicBool>,
}

impl Guardia {
    /// La guardia del hilo que la crea, que tiene que ser el que luego abre la ventana.
    pub fn nueva() -> Guardia {
        Guardia {
            hilo: thread::current().id(),
            pintada: Arc::default(),
            avisada: Arc::default(),
        }
    }

    /// Si ya se ha pintado alguna pantalla.
    pub fn pintada(&self) -> bool {
        self.pintada.load(Ordering::SeqCst)
    }

    pub fn marcar_pintada(&self) {
        self.pintada.store(true, Ordering::SeqCst);
    }

    /// Si un pánico en este hilo, ahora, tiene que dar el aviso. Solo dice que sí una vez, y nunca después de la
    /// primera pantalla ni en otro hilo: un fallo en una orden (`blocking`) no impide pintar la ventana.
    pub fn toca_avisar(&self) -> bool {
        thread::current().id() == self.hilo
            && !self.pintada()
            && !self.avisada.swap(true, Ordering::SeqCst)
    }

    /// Pone el `panic` hook: primero el que hubiera (dice qué falló) y después `aviso`, si toca.
    pub fn instalar(&self, aviso: impl Fn() + Send + Sync + 'static) {
        let guardia = self.clone();
        let anterior = panic::take_hook();
        panic::set_hook(Box::new(move |info| {
            anterior(info);
            if guardia.toca_avisar() {
                aviso();
            }
        }));
    }
}

/// Por dónde va el último fotograma.
#[derive(Default, PartialEq)]
enum Paso {
    #[default]
    SinDibujar,
    Dibujado,
    Presentado,
    Cerrado,
}

/// Sigue los fotogramas de la ventana: hay pantalla pintada cuando se presenta lo dibujado y Freya sigue adelante sin
/// rehacer el controlador gráfico. Freya anuncia la presentación también si falla (`freya-winit` 0.5.4,
/// `renderer.rs`): rehace entonces el controlador justo después de cerrar el fotograma, y solo lo anuncia si lo
/// consigue; un pánico ahí tiene que dar el aviso. Por eso el fotograma cerrado se da por bueno en el evento
/// siguiente. Lo que OpenGL (`swap_buffers`) y el dibujo por software (`buffer.present()`) solo dejan en el registro
/// no se puede saber desde aquí: esos fotogramas cuentan como pintados.
pub struct Fotograma {
    guardia: Guardia,
    paso: Paso,
}

impl Fotograma {
    pub fn nuevo(guardia: &Guardia) -> Fotograma {
        Fotograma {
            guardia: guardia.clone(),
            paso: Paso::default(),
        }
    }

    /// El árbol está dibujado en la superficie de la ventana, sin presentar todavía.
    pub fn dibujado(&mut self) {
        self.paso = Paso::Dibujado;
    }

    /// Freya ha pasado de la presentación, haya salido bien o no.
    pub fn presentado(&mut self) {
        if self.paso == Paso::Dibujado {
            self.paso = Paso::Presentado;
        }
    }

    /// Freya ha acabado con el fotograma; si la presentación falló, ahora rehace el controlador. Dice si queda un
    /// fotograma por dar por bueno, para pedir el evento que lo haga aunque la ventana se quede quieta.
    pub fn cerrado(&mut self) -> bool {
        let presentado = self.paso == Paso::Presentado;
        if presentado {
            self.paso = Paso::Cerrado;
        }
        presentado
    }

    /// Freya sigue con otra cosa: si el fotograma estaba cerrado, no hubo que rehacer nada.
    pub fn sigue(&mut self) {
        if self.paso == Paso::Cerrado {
            self.paso = Paso::SinDibujar;
            self.guardia.marcar_pintada();
        }
    }

    /// Freya ha rehecho el controlador: lo anterior no cuenta y el nuevo aún no ha pintado nada.
    pub fn recuperado(&mut self) {
        self.paso = Paso::SinDibujar;
        self.guardia.pintada.store(false, Ordering::SeqCst);
    }
}

impl FreyaPlugin for Fotograma {
    fn plugin_id(&self) -> &'static str {
        "gvig-sin-gpu"
    }

    fn on_event(&mut self, event: &mut PluginEvent, handle: PluginHandle) {
        if let PluginEvent::GraphicsDriverChanged { .. } = event {
            return self.recuperado();
        }
        self.sigue();
        match event {
            PluginEvent::BeforePresenting { .. } => self.dibujado(),
            PluginEvent::AfterPresenting { .. } => self.presentado(),
            PluginEvent::AfterRedraw { window, .. } if self.cerrado() => {
                // Se atiende en la vuelta siguiente del bucle, ya pasada la recuperación.
                handle.send_event_loop_event(NativeEvent::Window(NativeWindowEvent {
                    window_id: window.id(),
                    action: NativeWindowEventAction::PollRunner,
                }));
            }
            _ => {}
        }
    }
}

/// `config` con la `guardia` pendiente de la primera pantalla pintada.
pub fn vigilar(config: LaunchConfig, guardia: &Guardia) -> LaunchConfig {
    config.with_plugin(Fotograma::nuevo(guardia))
}

/// Da el aviso en la terminal y, en Windows, en un cuadro nativo, y sale con error. Corre dentro del `panic` hook:
/// nada aquí puede entrar en pánico.
pub fn avisar_y_salir(texto: &str) -> ! {
    let _ = writeln!(std::io::stderr(), "\n{PRODUCTO}: {texto}");
    #[cfg(windows)]
    cuadro(texto);
    std::process::exit(1)
}

/// El cuadro nativo, en un hilo propio: su bucle de mensajes no vuelve a entrar en la ventana que está fallando.
#[cfg(windows)]
fn cuadro(texto: &str) {
    use windows_sys::Win32::UI::WindowsAndMessaging::{
        MB_ICONERROR, MB_OK, MB_SETFOREGROUND, MessageBoxW,
    };

    fn ancho(texto: &str) -> Vec<u16> {
        texto.encode_utf16().chain([0]).collect()
    }
    let (texto, titulo) = (ancho(texto), ancho(PRODUCTO));
    let hilo = thread::Builder::new().spawn(move || {
        // SAFETY: las dos cadenas acaban en cero y viven hasta que la llamada vuelve; sin ventana madre.
        unsafe {
            MessageBoxW(
                std::ptr::null_mut(),
                texto.as_ptr(),
                titulo.as_ptr(),
                MB_OK | MB_ICONERROR | MB_SETFOREGROUND,
            )
        };
    });
    if let Ok(hilo) = hilo {
        let _ = hilo.join();
    }
}
