//! Con qué trabaja la pantalla ([`Entorno`]) y cómo corre una orden fuera del hilo de la ventana ([`Ocupado`]). El
//! `Ejecutor` del núcleo entra en el `Entorno` en el paso 2.

use freya::prelude::*;

use crate::textos::Idioma;

/// Con qué trabaja la pantalla; los tests dan uno falso. El componente raíz lo deja en el contexto.
#[derive(Clone)]
pub struct Entorno {
    /// El idioma con el que arranca la pantalla.
    pub idioma: Idioma,
    /// Si la ventana sigue el tema del sistema por su cuenta (Linux): los tests no.
    pub sigue_tema: bool,
}

impl Entorno {
    /// El de verdad: el idioma y el tema de esta máquina.
    pub fn del_sistema() -> Entorno {
        Entorno {
            idioma: Idioma::del_sistema(),
            sigue_tema: true,
        }
    }
}

/// La orden en curso de un bloque de la pantalla, o ninguna. `M` dice cuál es.
pub struct Ocupado<M: 'static>(State<Option<M>>);

impl<M> Clone for Ocupado<M> {
    fn clone(&self) -> Self {
        *self
    }
}

impl<M> Copy for Ocupado<M> {}

impl<M> PartialEq for Ocupado<M> {
    fn eq(&self, otro: &Self) -> bool {
        self.0 == otro.0
    }
}

/// El estado de ocupado de un bloque. El componente que lo pide tiene que durar tanto como la ventana.
pub fn use_ocupado<M: 'static>() -> Ocupado<M> {
    Ocupado(use_state(|| None))
}

impl<M: Copy + 'static> Ocupado<M> {
    /// Lo que corre ahora; leerlo suscribe al componente.
    pub fn en_curso(&self) -> Option<M> {
        *self.0.read()
    }

    /// Corre `trabajo` fuera del hilo de la ventana y vuelve a él con su resultado en `vuelta`. Mientras tanto,
    /// [`Self::en_curso`] da `cual`. Con otra orden en curso no hace nada.
    pub fn lanzar<R: Send + 'static>(
        self,
        cual: M,
        trabajo: impl FnOnce() -> R + Send + 'static,
        vuelta: impl FnOnce(R) + 'static,
    ) {
        let mut en_curso = self.0;
        if en_curso.peek().is_some() {
            return;
        }
        en_curso.set(Some(cual));
        // De la ventana, no del componente: el botón que la lanza puede desaparecer antes de que acabe.
        spawn_in_window(async move {
            let resultado = blocking::unblock(trabajo).await;
            vuelta(resultado);
            en_curso.set(None);
        });
    }
}
