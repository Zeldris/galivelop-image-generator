//! La marca (docs/marca.md) sobre `installer/app/src`: colores solo en `tema.rs`; radios, sombras, degradados,
//! desenfoques y animaciones, en ningún sitio; y cada color de Estado, con su icono.
//!
//! El examen mira palabras del código, no comentarios; en las cadenas solo busca colores escritos. Es una búsqueda
//! de texto: lo que Freya trae con esquinas, sombra o movimiento se rechaza por su nombre.
//!
//! Límites conocidos: una tupla de tres o cuatro enteros de 0 a 255 que no sigue a un nombre (`(255, 0, 0)`) se lee como
//! color, porque Freya la convierte en uno; una coordenada o un tamaño así de pequeño, como `(1, 0, 0)`, se rechaza
//! también. Se escribe con un tipo con nombre (`Punto(1, 0, 0)`) o fuera de `src`.

use std::fs;
use std::path::{Path, PathBuf};

use freya::prelude::*;
use freya_testing::prelude::*;
use gvig_instalador::tema::{self, Estado};

const COLOR: &str = "color fuera de tema.rs";
const RADIO: &str = "radio";
const SOMBRA: &str = "sombra";
const DEGRADADO: &str = "degradado";
const DESENFOQUE: &str = "desenfoque";
const ANIMACION: &str = "animación";
const COMPONENTE: &str = "componente de Freya con radio, sombra o movimiento propios";

/// Componentes de freya-components 0.5.4 cuyo tema o código pone radios, sombras o animaciones.
const COMPONENTES: &[&str] = &[
    "Accordion",
    "Button",
    "ButtonSegment",
    "Calendar",
    "Card",
    "Checkbox",
    "Chip",
    "CircularLoader",
    "ColorPicker",
    "ContextMenu",
    "FloatingTab",
    "ImageViewer",
    "Input",
    "Link",
    "Loader",
    "Menu",
    "MenuButton",
    "MenuContainer",
    "MenuItem",
    "OverflowedContent",
    "Popup",
    "Portal",
    "ProgressBar",
    "RadioItem",
    "ResizableContainer",
    "ResizableHandle",
    "ScrollBar",
    "ScrollThumb",
    "ScrollView",
    "SegmentedButton",
    "Select",
    "SideBarItem",
    "Skeleton",
    "Slider",
    "SubMenu",
    "SvgViewer",
    "Switch",
    "Table",
    "Tile",
    "TitlebarButton",
    "Tooltip",
    "TooltipContainer",
    "VirtualScrollView",
];

#[derive(Debug, PartialEq)]
enum Pieza {
    Palabra(String),
    Cadena(String),
    Signo(char),
}

/// El código partido en piezas con su línea (desde 1), sin comentarios.
fn piezas(fuente: &str) -> Vec<(usize, Pieza)> {
    let c: Vec<char> = fuente.chars().collect();
    let es_nombre = |x: char| x.is_alphanumeric() || x == '_';
    let (mut i, mut linea, mut salida) = (0, 1, Vec::new());
    while i < c.len() {
        let sigue = c.get(i + 1).copied();
        if c[i] == '\n' {
            linea += 1;
            i += 1;
        } else if c[i] == '/' && sigue == Some('/') {
            while i < c.len() && c[i] != '\n' {
                i += 1;
            }
        } else if c[i] == '/' && sigue == Some('*') {
            let mut hondo = 0;
            while i < c.len() {
                if c[i] == '/' && c.get(i + 1) == Some(&'*') {
                    hondo += 1;
                    i += 2;
                } else if c[i] == '*' && c.get(i + 1) == Some(&'/') {
                    hondo -= 1;
                    i += 2;
                    if hondo == 0 {
                        break;
                    }
                } else {
                    linea += usize::from(c[i] == '\n');
                    i += 1;
                }
            }
        } else if c[i] == '"' {
            // Cadena normal o cruda: la cruda lleva `r` y almohadillas delante.
            let mut atras = i;
            let mut almohadillas = 0;
            while atras > 0 && c[atras - 1] == '#' {
                atras -= 1;
                almohadillas += 1;
            }
            let cruda = atras > 0 && c[atras - 1] == 'r';
            if cruda {
                salida.truncate(salida.len() - almohadillas - 1);
            }
            let desde = linea;
            let mut texto = String::new();
            i += 1;
            while i < c.len() {
                if !cruda && c[i] == '\\' {
                    linea += usize::from(c.get(i + 1) == Some(&'\n'));
                    i += 2;
                    continue;
                }
                let cierra = c[i] == '"'
                    && (!cruda || (1..=almohadillas).all(|n| c.get(i + n) == Some(&'#')));
                if cierra {
                    i += 1 + if cruda { almohadillas } else { 0 };
                    break;
                }
                linea += usize::from(c[i] == '\n');
                texto.push(c[i]);
                i += 1;
            }
            salida.push((desde, Pieza::Cadena(texto)));
        } else if c[i] == '\'' && (sigue == Some('\\') || c.get(i + 2) == Some(&'\'')) {
            // Un carácter (`'"'`), no un tiempo de vida.
            i += 2;
            while i < c.len() && c[i] != '\'' {
                i += 1;
            }
            i += 1;
        } else if es_nombre(c[i]) {
            let desde = i;
            while i < c.len() && es_nombre(c[i]) {
                i += 1;
            }
            salida.push((linea, Pieza::Palabra(c[desde..i].iter().collect())));
        } else {
            if !c[i].is_whitespace() {
                salida.push((linea, Pieza::Signo(c[i])));
            }
            i += 1;
        }
    }
    salida
}

/// `#rgb`, `#rgba`, `#rrggbb`, `#rrggbbaa` o una función de color de CSS dentro de una cadena.
fn cadena_con_color(texto: &str) -> bool {
    let hexadecimal = texto.match_indices('#').any(|(en, _)| {
        // Un `#` tras un carácter de enlace es un ancla (`…/README#add`), no un color.
        let antes = texto[..en].chars().next_back();
        if antes.is_some_and(|c| c.is_alphanumeric() || "/-_.~%?=&".contains(c)) {
            return false;
        }
        let resto = &texto[en + 1..];
        let n = resto.chars().take_while(char::is_ascii_hexdigit).count();
        let despues = resto[n..].chars().next();
        // «PR #100», «issue #1234»: tres o cuatro cifras sueltas dentro de un texto son un número, no un color.
        let numero = n < 6
            && resto[..n].chars().all(|c| c.is_ascii_digit())
            && !texto.trim().eq(&texto[en..en + 1 + n]);
        matches!(n, 3 | 4 | 6 | 8) && !despues.is_some_and(char::is_alphanumeric) && !numero
    });
    let funcion = ["rgb(", "rgba(", "hsl(", "hsla(", "oklab(", "oklch("]
        .iter()
        .any(|f| texto.contains(f));
    hexadecimal || funcion
}

/// El valor de un entero escrito (`255`, `0xff`, `255u8`).
fn entero(palabra: &str) -> Option<u64> {
    let p = palabra.replace('_', "");
    let p = ["u8", "u16", "u32", "i32", "usize"]
        .iter()
        .find_map(|s| p.strip_suffix(s))
        .unwrap_or(&p);
    match p.strip_prefix("0x") {
        Some(h) => u64::from_str_radix(h, 16).ok(),
        None => p.parse().ok(),
    }
}

/// `0xrrggbb` o `0xffrrggbb`. Con ocho cifras solo cuenta el opaco: `0x0800_0000` (una bandera de Windows) no es un color.
/// Un color con alfa va dentro de `color(…)`, `background(…)` o `fill(…)`, que se examinan aparte.
fn entero_de_color(palabra: &str) -> bool {
    let p = palabra.replace('_', "");
    let p = p.strip_suffix("u32").unwrap_or(&p);
    p.strip_prefix("0x").is_some_and(|h| {
        h.chars().all(|c| c.is_ascii_hexdigit())
            && (h.len() == 6 || (h.len() == 8 && h[..2].eq_ignore_ascii_case("ff")))
    })
}

/// Las piezas hasta el `;` que cierra la frase.
fn hasta_punto_y_coma(resto: &[(usize, Pieza)]) -> &[(usize, Pieza)] {
    let fin = resto
        .iter()
        .position(|(_, x)| matches!(x, Pieza::Signo(';')))
        .unwrap_or(resto.len());
    &resto[..fin]
}

/// ¿Importa un `use` algún componente de la lista? Mira hasta su `;`.
fn usa_componente(resto: &[(usize, Pieza)]) -> bool {
    hasta_punto_y_coma(resto)
        .iter()
        .any(|(_, x)| matches!(x, Pieza::Palabra(w) if COMPONENTES.contains(&w.as_str())))
}

/// ¿Es un `type T = …Color;`? Mira hasta su `;`.
fn alias_de_color(resto: &[(usize, Pieza)]) -> bool {
    let frase = hasta_punto_y_coma(resto);
    let Some(igual) = frase
        .iter()
        .position(|(_, x)| matches!(x, Pieza::Signo('=')))
    else {
        return false;
    };
    frase[igual..]
        .iter()
        .any(|(_, x)| matches!(x, Pieza::Palabra(w) if w == "Color"))
}

/// La regla que rompe una palabra del código allí donde esté.
fn en_cualquier_sitio(palabra: &str) -> Option<&'static str> {
    let p = palabra.to_lowercase();
    // Los rectángulos redondeados de Skia; «rrect» suelto casaría con «correcto».
    let de_skia = p
        .split('_')
        .any(|t| ["rrect", "drrect", "skrrect"].contains(&t))
        || ["round_rect", "roundrect", "corner_path"]
            .iter()
            .any(|n| p.contains(n));
    if p.contains("corner_radius")
        || p.contains("cornerradius")
        || p.starts_with("rounded")
        || de_skia
    {
        Some(RADIO)
    } else if p.contains("shadow") || p == "maskfilter" || p == "set_mask_filter" {
        Some(SOMBRA)
    } else if p.contains("gradient") || p.contains("shader") {
        Some(DEGRADADO)
    } else if p.contains("blur") || p == "imagefilter" || p == "image_filters" {
        Some(DESENFOQUE)
    } else if p.contains("animat")
        || palabra.starts_with("Anim")
        || p.contains("transition")
        || p == "use_cursor_blink"
    {
        Some(ANIMACION)
    } else {
        None
    }
}

/// Las líneas de `fuente` que rompen la marca. En `tema.rs` (`es_tema`) los colores están permitidos.
fn examinar(fuente: &str, es_tema: bool) -> Vec<(usize, &'static str)> {
    let p = piezas(fuente);
    let signo = |i: usize, s: char| matches!(p.get(i), Some((_, Pieza::Signo(x))) if *x == s);
    let palabra = |i: usize| match p.get(i) {
        Some((_, Pieza::Palabra(w))) => Some(w.as_str()),
        _ => None,
    };
    let mut halladas = Vec::new();
    for (i, (linea, pieza)) in p.iter().enumerate() {
        let mut anotar = |regla| halladas.push((*linea, regla));
        match pieza {
            Pieza::Cadena(texto) if !es_tema && cadena_con_color(texto) => anotar(COLOR),
            Pieza::Palabra(w) => {
                if let Some(regla) = en_cualquier_sitio(w) {
                    anotar(regla);
                }
                if COMPONENTES.contains(&w.as_str()) && signo(i + 1, ':') && signo(i + 2, ':') {
                    anotar(COMPONENTE);
                }
                // `radio()` devuelve un `RadioItem` sin nombrarlo.
                let es_metodo_o_definicion =
                    i > 0 && (signo(i - 1, '.') || palabra(i - 1) == Some("fn"));
                if w == "radio" && signo(i + 1, '(') && !es_metodo_o_definicion {
                    anotar(COMPONENTE);
                }
                // `use …::Button as B;` o `use …::{label, Button};`: nombrar el componente al importarlo ya lo trae.
                if w == "use" && usa_componente(&p[i + 1..]) {
                    anotar(COMPONENTE);
                }
                if es_tema {
                    continue;
                }
                // `type T = …Color;` y `<Color>::RED`: el alias o los ángulos esconden `Color::`.
                if w == "type" && alias_de_color(&p[i + 1..]) {
                    anotar(COLOR);
                }
                if w == "Color" && signo(i + 1, '>') && signo(i + 2, ':') && signo(i + 3, ':') {
                    anotar(COLOR);
                }
                // `Color::lo_que_sea`, `Color as C` y los tipos de color de Skia.
                if (w == "Color" && signo(i + 1, ':') && signo(i + 2, ':'))
                    || (w == "Color" && palabra(i + 1) == Some("as"))
                    || w == "SkColor"
                    || ["Color4f", "SkColor4f", "SkHSV", "SkRGB"].contains(&w.as_str())
                    || ["set_argb", "set_rgb", "to_color"].contains(&w.as_str())
                    || entero_de_color(w)
                    || [
                        "with_a",
                        "with_af32",
                        "with_h",
                        "with_s",
                        "with_v",
                        "mul_if",
                    ]
                    .contains(&w.as_str())
                {
                    anotar(COLOR);
                }
                // Freya convierte un entero en color.
                if [
                    "color",
                    "background",
                    "fill",
                    "cursor_color",
                    "highlight_color",
                ]
                .contains(&w.as_str())
                    && signo(i + 1, '(')
                    && palabra(i + 2).and_then(entero).is_some()
                {
                    anotar(COLOR);
                }
            }
            // Freya convierte en color una tupla de tres o cuatro bytes: `(255, 0, 0)`.
            Pieza::Signo('(')
                if !es_tema
                    && (i == 0
                        || palabra(i - 1)
                            .is_none_or(|w| ["return", "else", "break", "in"].contains(&w))) =>
            {
                let byte = |j: usize| palabra(j).and_then(entero).is_some_and(|v| v <= 255);
                if byte(i + 1)
                    && signo(i + 2, ',')
                    && byte(i + 3)
                    && signo(i + 4, ',')
                    && byte(i + 5)
                    && (signo(i + 6, ')') || signo(i + 6, ','))
                {
                    anotar(COLOR);
                }
            }
            _ => {}
        }
    }
    halladas.dedup();
    halladas
}

fn archivos_rust(carpeta: &Path, salida: &mut Vec<PathBuf>) {
    for entrada in fs::read_dir(carpeta).expect("carpeta de código") {
        let ruta = entrada.expect("entrada").path();
        if ruta.is_dir() {
            archivos_rust(&ruta, salida);
        } else if ruta.extension().is_some_and(|e| e == "rs") {
            salida.push(ruta);
        }
    }
}

#[test]
fn el_codigo_del_instalador_cumple_la_marca() {
    let src = Path::new(env!("CARGO_MANIFEST_DIR")).join("src");
    let mut archivos = Vec::new();
    archivos_rust(&src, &mut archivos);
    let tema = src.join("tema.rs");
    assert!(archivos.contains(&tema), "falta tema.rs en lo examinado");
    assert!(archivos.len() >= 3, "se examinan muy pocos archivos");
    let mut informe = Vec::new();
    for ruta in &archivos {
        let fuente = fs::read_to_string(ruta).expect("código legible");
        for (linea, regla) in examinar(&fuente, *ruta == tema) {
            informe.push(format!("{}:{linea}: {regla}", ruta.display()));
        }
    }
    assert!(
        informe.is_empty(),
        "fuera de marca:\n{}",
        informe.join("\n")
    );
}

#[test]
fn cada_color_de_estado_sale_con_su_icono() {
    fn app() -> impl IntoElement {
        [Estado::Bien, Estado::Atencion, Estado::Fallo]
            .into_iter()
            .fold(rect(), |caja, estado| {
                caja.child(tema::CLARO.senal(estado, "texto"))
            })
    }
    let mut prueba = launch_test(app);
    prueba.sync_and_update();
    let salen =
        prueba.find_many(|_, elemento| Label::try_downcast(elemento).map(|l| l.text.to_string()));
    assert_eq!(salen, ["✓ texto", "◌ texto", "✗ texto"]);
}

/// El color de `--token` en el primer bloque de `tokens.css` que lo declara a partir de `desde`.
fn token(css: &str, desde: &str, nombre: &str) -> Color {
    let bloque = &css[css.find(desde).expect("bloque")..];
    let marca = format!("--{nombre}: #");
    let en = bloque
        .find(&marca)
        .unwrap_or_else(|| panic!("falta --{nombre}"))
        + marca.len();
    let v = |i: usize| u8::from_str_radix(&bloque[en + i..en + i + 2], 16).expect("hexadecimal");
    Color::from_rgb(v(0), v(2), v(4))
}

/// Las paletas de `tema.rs` dicen lo mismo que los tokens de la interfaz web (la marca de este repo).
#[test]
fn las_paletas_de_tema_rs_siguen_a_tokens_css() {
    let ruta = Path::new(env!("CARGO_MANIFEST_DIR")).join("../../gvig/ui/css/tokens.css");
    let css = fs::read_to_string(ruta).expect("tokens.css legible");
    for (desde, p) in [
        (":root {", tema::CLARO),
        (":root[data-theme=\"dark\"]", tema::OSCURO),
    ] {
        for (nombre, color) in [
            ("bg", p.fondo),
            ("surface", p.panel),
            ("surface-2", p.plano),
            ("text", p.tinta),
            ("text-2", p.tinta_2),
            ("text-3", p.tinta_3),
            ("rule", p.filete),
            ("border", p.borde_campo),
            ("accent-text", p.acento),
            ("accent", p.acento_vivo),
            ("on-accent", p.sobre_acento),
            ("focus", p.foco),
            ("grid", p.reticula),
        ] {
            assert_eq!(color, token(&css, desde, nombre), "{desde} --{nombre}");
        }
    }
}

/// Contraste de WCAG 2 entre dos colores opacos.
fn contraste(a: Color, b: Color) -> f64 {
    let luz = |c: Color| {
        let canal = |v: u8| {
            let v = f64::from(v) / 255.0;
            if v <= 0.04045 {
                v / 12.92
            } else {
                ((v + 0.055) / 1.055).powf(2.4)
            }
        };
        0.2126 * canal(c.r()) + 0.7152 * canal(c.g()) + 0.0722 * canal(c.b())
    };
    let (x, y) = (luz(a), luz(b));
    (x.max(y) + 0.05) / (x.min(y) + 0.05)
}

#[test]
fn los_contrastes_cumplen_en_los_dos_modos() {
    for (modo, p) in [("claro", tema::CLARO), ("oscuro", tema::OSCURO)] {
        for (fondo, detras) in [("fondo", p.fondo), ("panel", p.panel)] {
            for (nombre, color) in [
                ("tinta", p.tinta),
                ("tinta_2", p.tinta_2),
                ("tinta_3", p.tinta_3),
                ("acento", p.acento),
            ] {
                let c = contraste(color, detras);
                assert!(c >= 4.5, "{modo}: {nombre} sobre {fondo} da {c:.2}");
            }
            for (nombre, color) in [("borde_campo", p.borde_campo), ("foco", p.foco)] {
                let c = contraste(color, detras);
                assert!(c >= 3.0, "{modo}: {nombre} sobre {fondo} da {c:.2}");
            }
        }
        let c = contraste(p.sobre_acento, p.acento_vivo);
        assert!(c >= 4.5, "{modo}: sobre_acento en el relleno da {c:.2}");
    }
}

/// Los colores de Estado son privados: se leen de las etiquetas ya montadas, primero en claro y luego en oscuro.
#[test]
fn los_colores_de_estado_cumplen_en_los_dos_modos() {
    fn app() -> impl IntoElement {
        [tema::CLARO, tema::OSCURO]
            .into_iter()
            .fold(rect(), |mut caja, p| {
                for estado in [Estado::Bien, Estado::Atencion, Estado::Fallo] {
                    caja = caja.child(p.senal(estado, "x"));
                }
                caja
            })
    }
    let mut prueba = launch_test(app);
    prueba.sync_and_update();
    let colores = prueba
        .find_many(|_, elemento| Label::try_downcast(elemento).map(|l| l.text_style_data.color));
    assert_eq!(colores.len(), 6);
    for (i, color) in colores.into_iter().enumerate() {
        let p = if i < 3 { tema::CLARO } else { tema::OSCURO };
        let Some(Fill::Color(color)) = color else {
            panic!("estado {i} sin color plano");
        };
        let c = contraste(color, p.panel);
        assert!(c >= 4.5, "estado {i} sobre panel da {c:.2}");
    }
}

mod detector {
    use super::*;

    fn reglas(fuente: &str) -> Vec<(usize, &'static str)> {
        examinar(fuente, false)
    }

    #[test]
    fn colores_escritos() {
        for codigo in [
            "let c = \"#0d171e\";",
            "let c = \"#fff\";",
            "let c = r#\"#0d171eff\"#;",
            "let c = \"rgb(1 2 3)\";",
            "let c = Color::from_rgb(1, 2, 3);",
            "let c = Color::from_hex(x);",
            "let c = Color::RED;",
            "use freya::prelude::Color as C;",
            "rect().background((255, 0, 0))",
            "rect().background((255u8, 0, 0, 0.5))",
            "rect().background(0)",
            "let c = 0xff00ff;",
            "let c = 0xff00ff00;",
            "rect().cursor_color(0)",
            "paragraph().highlight_color(255)",
            "fn f() -> Color { return (255, 0, 0); }",
            "let c = if x { 1 } else { (255, 0, 0) };",
            "type T = Color; let c = T::RED;",
            "type T = freya::prelude::Color;",
            "let c = <Color>::RED;",
            "let c = <freya::prelude::Color>::RED;",
            "let c = SkColor::WHITE;",
            "c.with_a(10)",
            "let c = SkColor4f::new(r, g, b, a);",
            "paint.set_argb(255, r, g, b)",
            "paint.set_rgb(r, g, b)",
            "let h = SkHSV { h, s, v };",
            "let c = SkRGB::from(x);",
            "hsv.to_color(a)",
        ] {
            assert_eq!(reglas(codigo), [(1, COLOR)], "{codigo}");
        }
    }

    #[test]
    fn en_tema_rs_se_permiten_colores_pero_nada_mas() {
        assert!(examinar("const C: Color = Color::from_rgb(1, 2, 3);", true).is_empty());
        assert_eq!(examinar("rect().corner_radius(8.)", true), [(1, RADIO)]);
    }

    #[test]
    fn radios_sombras_degradados_desenfoques_y_animaciones() {
        for (codigo, regla) in [
            ("rect().corner_radius(8.)", RADIO),
            ("let r = CornerRadius::new_all(8.);", RADIO),
            ("rect().rounded_full()", RADIO),
            ("rect().shadow(s)", SOMBRA),
            ("label().text_shadow(s)", SOMBRA),
            ("let g = LinearGradient::new();", DEGRADADO),
            ("rect().blur(4.)", DESENFOQUE),
            ("rect().backdrop_blur(4.)", DESENFOQUE),
            ("let a = use_animation(f);", ANIMACION),
            ("let a = AnimNum::new(0., 1.);", ANIMACION),
            ("use freya::animation::*;", ANIMACION),
            ("Button::new()", COMPONENTE),
            ("CircularLoader::new()", COMPONENTE),
            ("canvas.draw_rrect(r, &p)", RADIO),
            ("canvas.clip_rrect(r, None, true)", RADIO),
            ("canvas.draw_drrect(a, b, &p)", RADIO),
            ("let r = RRect::new_rect_xy(a, 8., 8.);", RADIO),
            ("let r = SkRRect::new();", RADIO),
            ("canvas.draw_round_rect(a, 8., 8., &p)", RADIO),
            ("path.add_rrect(r, None)", RADIO),
            ("PathEffect::corner_path(8.)", RADIO),
            ("paint.set_mask_filter(f)", SOMBRA),
            ("OverflowedContent::new()", COMPONENTE),
            ("Portal::new()", COMPONENTE),
            ("ScrollBar::new()", COMPONENTE),
            ("ScrollThumb::new()", COMPONENTE),
            ("TitlebarButton::new()", COMPONENTE),
            ("ImageViewer::new(s)", COMPONENTE),
            ("SvgViewer::new(s)", COMPONENTE),
            ("let c = use_cursor_blink(true, c);", ANIMACION),
            ("rect().child(radio())", COMPONENTE),
            ("use freya::prelude::Button as B;", COMPONENTE),
            ("use freya::prelude::{label, Button};", COMPONENTE),
            ("use freya_components::table::Table;", COMPONENTE),
        ] {
            assert_eq!(reglas(codigo), [(1, regla)], "{codigo}");
        }
    }

    /// Lo que piden la retícula y el chaflán en `tema.rs`, y palabras que solo se parecen a las prohibidas.
    #[test]
    fn el_dibujo_a_mano_de_tema_rs_se_admite() {
        let codigo = "RenderCallback::new(|c: &mut FillRenderContext| { let mut p = Paint::default(); \
             p.set_color(SkColor::from_argb(a, r, g, b)); let mut t = PathBuilder::new(); \
             t.line_to((w, h)); canvas.draw_rect(SkRect::from_wh(w, h), &p); canvas.draw_path(&t.detach(), &p); })";
        assert!(
            examinar(codigo, true).is_empty(),
            "{:?}",
            examinar(codigo, true)
        );
        for codigo in [
            "let correcto = es_correcto();",
            "fn radio() {}",
            "x.radio()",
        ] {
            assert!(reglas(codigo).is_empty(), "{codigo}: {:?}", reglas(codigo));
        }
    }

    #[test]
    fn los_comentarios_y_los_textos_no_cuentan() {
        for codigo in [
            "// rect().corner_radius(8.) y \"#fff\"",
            "/* Color::RED\n /* anidado */ shadow */ let a = 1;",
            "let t = \"sin sombra, blur ni animation\";",
            "let t = \"issue #12 y #[x]\";",
            "#[derive(Debug)] struct A<'a>(&'a str);",
            "let p = punto(1, 2, 3); let q = (1, 2);",
            "rect().background(tema::CLARO.fondo).color(paleta.tinta)",
            "let banderas = 0x0800_0000;",
            "let t = \"PR #100\";",
            "let t = \"https://github.com/Zeldris/galivelop-terminal#add\";",
            "let t = \"véase la issue #1234\";",
            "use freya::prelude::{label, rect};",
            "fn f(c: Color) -> Color { c }",
        ] {
            assert!(reglas(codigo).is_empty(), "{codigo}: {:?}", reglas(codigo));
        }
    }

    #[test]
    fn la_linea_es_la_buena_tambien_con_crlf_y_comillas_sueltas() {
        let codigo =
            "let q = '\"';\r\n/*\r\n*/\r\nlet t = \"a\r\nb\";\r\nlet c = Color::RED; // nota\r\n";
        assert_eq!(reglas(codigo), [(6, COLOR)]);
        assert_eq!(
            reglas("let u = \"http://x\"; let c = Color::RED;"),
            [(1, COLOR)]
        );
    }
}
