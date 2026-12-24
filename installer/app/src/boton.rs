//! El botón propio de la marca: mono en mayúsculas, filete y chaflán de 10 px (los de Freya traen radios).

use freya::prelude::*;

use crate::tema::{self, Paleta};

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Clase {
    /// Filete y texto de acento sobre panel.
    Normal,
    /// Relleno del acento vivo.
    Principal,
    /// Una opción de un grupo (el cambio de idioma): sin filete; la activa, rellena de tinta.
    Opcion { activa: bool },
}

#[derive(PartialEq)]
pub struct Boton {
    texto: String,
    nombre: Option<String>,
    clase: Clase,
    desactivado: bool,
    id: Option<AccessibilityId>,
    autofoco: bool,
    al_pulsar: EventHandler<()>,
}

/// Un botón que lee `texto`, en mayúsculas.
pub fn boton(texto: &str, clase: Clase, mut al_pulsar: impl FnMut() + 'static) -> Boton {
    Boton {
        texto: texto.to_uppercase(),
        nombre: None,
        clase,
        desactivado: false,
        id: None,
        autofoco: false,
        al_pulsar: EventHandler::new(move |()| al_pulsar()),
    }
}

impl Boton {
    /// Su nombre para las ayudas técnicas, cuando el texto no basta.
    pub fn nombre(mut self, nombre: &str) -> Self {
        self.nombre = Some(nombre.to_string());
        self
    }

    /// Desactivado guarda su sitio y el foco, y pulsarlo no hace nada.
    pub fn desactivado(mut self, desactivado: bool) -> Self {
        self.desactivado = desactivado;
        self
    }

    /// Con un identificador dado, quien lo crea puede devolverle el foco.
    pub fn id(mut self, id: AccessibilityId) -> Self {
        self.id = Some(id);
        self
    }

    /// Toma el foco al aparecer.
    pub fn autofoco(mut self) -> Self {
        self.autofoco = true;
        self
    }
}

/// Relleno, borde, texto y anillo de foco.
fn colores(
    p: Paleta,
    clase: Clase,
    desactivado: bool,
) -> (Option<Color>, Option<Color>, Color, Color) {
    if desactivado {
        // Opaco: `chaflan` con un relleno translúcido dejaría ver el color del borde.
        return (Some(p.plano), Some(p.filete), p.tinta_3, p.foco);
    }
    match clase {
        Clase::Normal => (Some(p.panel), Some(p.acento), p.acento, p.foco),
        Clase::Principal => (
            Some(p.acento_vivo),
            Some(p.acento_vivo),
            p.sobre_acento,
            p.sobre_acento,
        ),
        Clase::Opcion { activa: true } => (Some(p.tinta), None, p.fondo, p.fondo),
        Clase::Opcion { activa: false } => (None, None, p.tinta_3, p.foco),
    }
}

impl Component for Boton {
    fn render(&self) -> impl IntoElement {
        let propio = use_a11y();
        let a11y_id = self.id.unwrap_or(propio);
        let autofoco = self.autofoco;
        use_hook(move || {
            if autofoco {
                a11y_id.request_focus();
            }
        });
        let foco = use_focus(a11y_id);
        let p = tema::paleta_del_sistema();
        let (relleno, borde, tinta, anillo) = colores(p, self.clase, self.desactivado);
        let desactivado = self.desactivado;
        let activa = matches!(self.clase, Clase::Opcion { activa: true });
        let al_pulsar = self.al_pulsar.clone();
        let nombre = self.nombre.clone().unwrap_or_else(|| self.texto.clone());

        let mut texto = rect().padding((tema::ESP_6, tema::ESP_12)).child(
            label()
                .text(self.texto.clone())
                .max_lines(1)
                .font_family(tema::FUENTE_DATOS)
                .font_size(tema::TAM_DATOS)
                .font_weight(tema::PESO_DATOS_FUERTE)
                .letter_spacing(tema::TAM_DATOS * tema::RASTRO_DATOS)
                .color(tinta),
        );
        // El anillo va por dentro, donde el chaflán no lo corta, y no mueve nada.
        if foco() == Focus::Keyboard {
            texto = texto.border(
                Border::new()
                    .fill(anillo)
                    .width(tema::GROSOR_FOCO)
                    .alignment(BorderAlignment::Inner),
            );
        }

        let mut caja = rect()
            .a11y_id(a11y_id)
            .a11y_focusable(true)
            .a11y_role(AccessibilityRole::Button)
            .a11y_alt(nombre)
            .a11y_builder(move |nodo| {
                if desactivado {
                    nodo.set_disabled();
                }
                if activa {
                    nodo.set_selected(true);
                }
            })
            .padding(tema::ESP_2)
            .on_press(move |_| {
                if !desactivado {
                    al_pulsar.call(());
                }
            })
            .child(texto);
        if let Some(relleno) = relleno {
            let corte = match self.clase {
                Clase::Opcion { .. } => 0.0,
                _ => tema::CHAFLAN_BOTON,
            };
            caja = caja.background(tema::chaflan(corte, relleno, borde));
        }
        caja
    }
}
