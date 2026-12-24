//! La cabecera: icono y nombre a la izquierda; a la derecha, el cambio de idioma.

use freya::prelude::*;

use crate::boton::{Clase, boton};
use crate::tema;
use crate::textos::{Idioma, PRODUCTO};

#[derive(PartialEq)]
pub struct Cabecera {
    pub idioma: State<Idioma>,
}

impl Component for Cabecera {
    fn render(&self) -> impl IntoElement {
        let p = tema::paleta_del_sistema();
        let mut idioma = self.idioma;
        let actual = *idioma.read();
        let t = actual.textos();

        // Sin nombre para las ayudas técnicas: va junto al del producto.
        let icono = rect()
            .width(Size::px(tema::LADO_ICONO))
            .height(Size::px(tema::LADO_ICONO))
            .background(tema::icono());
        let nombre = label()
            .text(PRODUCTO.to_uppercase())
            .font_family(tema::FUENTE_TITULO)
            .font_size(tema::TAM_MARCA)
            .font_weight(tema::PESO_TITULO_FUERTE)
            .letter_spacing(tema::TAM_MARCA * tema::RASTRO_TITULO);

        let idiomas = [
            (Idioma::Es, t.cabecera.idioma_es),
            (Idioma::En, t.cabecera.idioma_en),
        ]
        .into_iter()
        .fold(
            rect()
                .horizontal()
                .padding(tema::ESP_4)
                .border(
                    Border::new()
                        .fill(p.filete)
                        .width(tema::GROSOR_FILETE)
                        .alignment(BorderAlignment::Inner),
                )
                .a11y_role(AccessibilityRole::Group)
                .a11y_alt(t.cabecera.idioma),
            |grupo, (cual, largo)| {
                let clase = Clase::Opcion {
                    activa: cual == actual,
                };
                grupo.child(boton(cual.sigla(), clase, move || idioma.set(cual)).nombre(largo))
            },
        );

        rect()
            .width(Size::fill())
            .background(p.panel)
            .child(
                rect()
                    .horizontal()
                    .width(Size::fill())
                    .main_align(Alignment::SpaceBetween)
                    .cross_align(Alignment::Center)
                    .padding((tema::ESP_12, tema::ESP_24))
                    .child(
                        rect()
                            .horizontal()
                            .cross_align(Alignment::Center)
                            .spacing(tema::ESP_12)
                            .child(icono)
                            .child(nombre),
                    )
                    .child(idiomas),
            )
            .child(
                rect()
                    .width(Size::fill())
                    .height(Size::px(tema::GROSOR_FILETE))
                    .background(p.filete),
            )
    }
}
