//! Los tokens de la marca (docs/marca.md y `gvig/ui/css/tokens.css`) como valores de Freya: **único sitio con
//! colores** (`tests/integracion/marca.rs`). Claro y oscuro, tipografías, tamaños, espaciados, grosores y medidas.

use freya::engine::prelude::{Canvas, Image, Paint, PathBuilder, SkData, SkRect};
use freya::prelude::{
    Color, Fill, FillRenderContext, Label, Platform, PreferredTheme, RenderCallback, RenderTarget,
    TextStyleExt, label,
};

/// Los colores de un modo. Los de Estado son privados: solo salen con su icono, por [`Paleta::senal`].
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct Paleta {
    pub fondo: Color,
    pub panel: Color,
    pub plano: Color,
    pub tinta: Color,
    pub tinta_2: Color,
    pub tinta_3: Color,
    pub filete: Color,
    pub borde_campo: Color,
    /// El violeta cuando es texto o borde.
    pub acento: Color,
    /// El violeta de la marca: rellenos, puntos y lo elegido.
    pub acento_vivo: Color,
    pub sobre_acento: Color,
    pub foco: Color,
    /// Líneas del papel cuadriculado.
    pub reticula: Color,
    estado_bien: Color,
    estado_atencion: Color,
    estado_fallo: Color,
}

/// El modo por defecto del Instalador.
pub const CLARO: Paleta = Paleta {
    fondo: Color::from_rgb(0xfb, 0xfc, 0xfd),
    panel: Color::from_rgb(0xff, 0xff, 0xff),
    plano: Color::from_rgb(0xf1, 0xf6, 0xf9),
    tinta: Color::from_rgb(0x13, 0x21, 0x2b),
    tinta_2: Color::from_rgb(0x4a, 0x5c, 0x69),
    tinta_3: Color::from_rgb(0x5a, 0x6d, 0x7a),
    filete: Color::from_rgb(0xb9, 0xcb, 0xd6),
    borde_campo: Color::from_rgb(0x6f, 0x84, 0x93),
    acento: Color::from_rgb(0x74, 0x53, 0xcc),
    acento_vivo: Color::from_rgb(0x7c, 0x5c, 0xd6),
    sobre_acento: Color::from_rgb(0xff, 0xff, 0xff),
    foco: Color::from_rgb(0x7c, 0x5c, 0xd6),
    reticula: Color::from_rgb(0xe3, 0xed, 0xf3),
    estado_bien: Color::from_rgb(0x3f, 0x5a, 0x4b),
    estado_atencion: Color::from_rgb(0x8a, 0x5a, 0x00),
    estado_fallo: Color::from_rgb(0xa3, 0x13, 0x5f),
};

/// El modo oscuro, cuando el sistema lo pide.
pub const OSCURO: Paleta = Paleta {
    fondo: Color::from_rgb(0x0d, 0x17, 0x1e),
    panel: Color::from_rgb(0x11, 0x1f, 0x29),
    plano: Color::from_rgb(0x16, 0x24, 0x2e),
    tinta: Color::from_rgb(0xe6, 0xee, 0xf3),
    tinta_2: Color::from_rgb(0x9f, 0xb2, 0xbf),
    tinta_3: Color::from_rgb(0x7d, 0x91, 0x9e),
    filete: Color::from_rgb(0x2b, 0x3d, 0x49),
    acento: Color::from_rgb(0x95, 0x77, 0xf3),
    foco: Color::from_rgb(0x95, 0x77, 0xf3),
    reticula: Color::from_rgb(0x16, 0x24, 0x2e),
    estado_bien: Color::from_rgb(0x8f, 0xb0, 0x9e),
    estado_atencion: Color::from_rgb(0xf2, 0xc1, 0x4e),
    estado_fallo: Color::from_rgb(0xf2, 0x7a, 0xb0),
    ..CLARO
};

/// La paleta que toca según lo que pide el sistema.
pub const fn paleta(preferido: PreferredTheme) -> Paleta {
    match preferido {
        PreferredTheme::Light => CLARO,
        PreferredTheme::Dark => OSCURO,
    }
}

/// La paleta de la ventana en curso, desde un componente: leerla lo suscribe, y si el sistema cambia se repinta.
/// Freya 0.5.4 saca el tema de winit 0.30, que en Linux no lo da: allí sale siempre el claro.
pub fn paleta_del_sistema() -> Paleta {
    paleta(*Platform::get().current_window().preferred_theme.read())
}

/// Los Estados de la marca.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Estado {
    Bien,
    Atencion,
    Fallo,
}

impl Estado {
    pub const fn icono(self) -> &'static str {
        match self {
            Estado::Bien => "✓",
            Estado::Atencion => "◌",
            Estado::Fallo => "✗",
        }
    }
}

impl Paleta {
    /// Un texto de Estado: su icono delante y su color. Es la única salida de los colores de Estado.
    pub fn senal(&self, estado: Estado, texto: &str) -> Label {
        let color = match estado {
            Estado::Bien => self.estado_bien,
            Estado::Atencion => self.estado_atencion,
            Estado::Fallo => self.estado_fallo,
        };
        label()
            .text(format!("{} {texto}", estado.icono()))
            .color(color)
    }
}

/// Familias de títulos, cuerpo y datos, con nombre propio: ninguna fuente del sistema se llama así, de modo que lo que
/// se pide con ellos sale del binario.
pub const FUENTE_TITULO: &str = "GVIG Titulo";
pub const FUENTE_CUERPO: &str = "GVIG Cuerpo";
pub const FUENTE_DATOS: &str = "GVIG Datos";

/// Las tipografías que van dentro del binario: los mismos archivos que la interfaz web (licencia en
/// `gvig/ui/fonts/OFL.txt`), por familia.
pub const FUENTES: [(&str, &[u8]); 3] = [
    (
        FUENTE_TITULO,
        include_bytes!("../../../gvig/ui/fonts/BigShouldersDisplay.ttf"),
    ),
    (
        FUENTE_CUERPO,
        include_bytes!("../../../gvig/ui/fonts/Literata.ttf"),
    ),
    (
        FUENTE_DATOS,
        include_bytes!("../../../gvig/ui/fonts/JetBrainsMono.ttf"),
    ),
];

pub const PESO_CUERPO: i32 = 400;
pub const PESO_TITULO_FUERTE: i32 = 800;
pub const PESO_DATOS_FUERTE: i32 = 500;

pub const TAM_CUERPO: f32 = 17.0;
pub const TAM_DATOS: f32 = 12.0;
pub const TAM_MARCA: f32 = 24.0;

/// Espaciado entre letras, como factor del tamaño (`em`).
pub const RASTRO_TITULO: f32 = 0.02;
pub const RASTRO_DATOS: f32 = 0.06;

/// Paso del papel cuadriculado.
pub const PASO_RETICULA: f32 = 24.0;

pub const ESP_2: f32 = 2.0;
pub const ESP_4: f32 = 4.0;
pub const ESP_6: f32 = 6.0;
pub const ESP_12: f32 = 12.0;
pub const ESP_24: f32 = 24.0;

/// Filetes y chaflanes (esquinas rectas o a 45°).
pub const GROSOR_FILETE: f32 = 1.0;
pub const GROSOR_FOCO: f32 = 2.0;
pub const CHAFLAN_BOTON: f32 = 10.0;
/// El lado del icono de la cabecera.
pub const LADO_ICONO: f32 = 36.0;

/// La ventana de diseño.
pub const ANCHO_VENTANA: f64 = 960.0;
pub const ALTO_VENTANA: f64 = 720.0;

/// Dónde empieza cada línea del papel a lo largo de `largo`: cada [`PASO_RETICULA`] desde 0.
pub fn lineas_reticula(largo: f32) -> impl Iterator<Item = f32> {
    // `as` satura: un largo negativo o que no es número da cero líneas.
    let lineas = (largo / PASO_RETICULA).ceil() as u32;
    (0..lineas).map(|n| n as f32 * PASO_RETICULA)
}

/// Los vértices, en el sentido del reloj desde arriba a la izquierda, de un rectángulo de `ancho`×`alto` con la
/// esquina de arriba a la derecha cortada `corte` px a 45°, metido `dentro` px por todos sus lados (el interior de su
/// borde). El corte no pasa del lado más corto.
pub fn contorno_chaflan(ancho: f32, alto: f32, corte: f32, dentro: f32) -> [(f32, f32); 5] {
    let (ancho, alto) = (ancho.max(0.0), alto.max(0.0));
    let dentro = dentro.min(ancho / 2.0).min(alto / 2.0).max(0.0);
    let (derecha, abajo) = (ancho - dentro, alto - dentro);
    // Para que la diagonal interior quede también a `dentro` px de la exterior.
    let corte = (corte - dentro * (2.0 - std::f32::consts::SQRT_2))
        .min(derecha - dentro)
        .min(abajo - dentro)
        .max(0.0);
    [
        (dentro, dentro),
        (derecha - corte, dentro),
        (derecha, dentro + corte),
        (derecha, abajo),
        (dentro, abajo),
    ]
}

fn pintura(color: Color, suave: bool) -> Paint {
    let mut pintura = Paint::default();
    pintura.set_anti_alias(suave);
    pintura.set_color(color);
    pintura
}

/// Un fondo dibujado a mano: Freya da el lienzo ya recortado al elemento, con su origen y en medidas lógicas.
fn dibujo(pinta: impl Fn(&Canvas, f32, f32) + 'static) -> Fill {
    Fill::Callback(RenderCallback::new(
        move |contexto: &mut FillRenderContext| {
            let (ancho, alto) = (contexto.size.width, contexto.size.height);
            if let RenderTarget::Background { canvas, .. } = &contexto.target {
                pinta(canvas, ancho, alto);
            }
        },
    ))
}

/// El papel cuadriculado: el fondo de la paleta con sus líneas de [`GROSOR_FILETE`] cada [`PASO_RETICULA`].
pub fn papel(paleta: Paleta) -> Fill {
    dibujo(move |lienzo, ancho, alto| {
        lienzo.draw_rect(SkRect::from_wh(ancho, alto), &pintura(paleta.fondo, false));
        let linea = pintura(paleta.reticula, false);
        for x in lineas_reticula(ancho) {
            lienzo.draw_rect(SkRect::from_xywh(x, 0.0, GROSOR_FILETE, alto), &linea);
        }
        for y in lineas_reticula(alto) {
            lienzo.draw_rect(SkRect::from_xywh(0.0, y, ancho, GROSOR_FILETE), &linea);
        }
    })
}

fn poligono(lienzo: &Canvas, vertices: [(f32, f32); 5], color: Color) {
    let [primero, resto @ ..] = vertices;
    let mut trazo = PathBuilder::new();
    trazo.move_to(primero);
    for vertice in resto {
        trazo.line_to(vertice);
    }
    trazo.close();
    lienzo.draw_path(&trazo.detach(), &pintura(color, true));
}

/// El fondo de un panel, un botón o la banda: `relleno` con el chaflán de `corte`,
/// [`CHAFLAN_BOTON`]) y, si lo lleva, su borde de [`GROSOR_FILETE`], diagonal incluida. Por la
/// esquina cortada se ve lo de detrás. El elemento no pone además `border`: dibujaría la esquina entera.
pub fn chaflan(corte: f32, relleno: Color, borde: Option<Color>) -> Fill {
    dibujo(move |lienzo, ancho, alto| {
        let fuera = contorno_chaflan(ancho, alto, corte, 0.0);
        match borde {
            Some(borde) => {
                poligono(lienzo, fuera, borde);
                let dentro = contorno_chaflan(ancho, alto, corte, GROSOR_FILETE);
                poligono(lienzo, dentro, relleno);
            }
            None => poligono(lienzo, fuera, relleno),
        }
    })
}

/// El icono de la aplicación (`iconos/icon.png`, sacado de `docs/icono.svg`), dibujado al tamaño del elemento.
pub fn icono() -> Fill {
    dibujo(move |lienzo, ancho, alto| {
        let datos = SkData::new_copy(include_bytes!("../iconos/icon.png"));
        if let Some(imagen) = Image::from_encoded(datos) {
            let destino = SkRect::from_wh(ancho, alto);
            let mut pintura = Paint::default();
            pintura.set_anti_alias(true);
            lienzo.draw_image_rect(imagen, None, destino, &pintura);
        }
    })
}
