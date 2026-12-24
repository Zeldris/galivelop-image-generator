//! Textos de pantalla del Instalador, en español e inglés. La voz es la de docs/marca.md: tuteo, frases cortas, sin
//! exclamaciones ni emojis; solo los iconos ✓ ◌ ✗. Los huecos se escriben `{nombre}` y se rellenan con [`rellenar`].
//!
//! Cada idioma llena el mismo [`Textos`]: si a uno le falta un texto, no compila.

/// El nombre del producto, igual en los dos idiomas.
pub const PRODUCTO: &str = "Galivelop IG";

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Idioma {
    Es,
    En,
}

impl Idioma {
    /// `es…` (`es`, `es-ES`, `es_ES.UTF-8`) → español; cualquier otro valor, vacío o ausente → inglés.
    pub fn de(lengua: Option<&str>) -> Idioma {
        let lengua = lengua.unwrap_or_default().trim().as_bytes();
        let es = lengua.len() >= 2
            && lengua[..2].eq_ignore_ascii_case(b"es")
            && !lengua.get(2).is_some_and(u8::is_ascii_alphabetic);
        if es { Idioma::Es } else { Idioma::En }
    }

    /// El idioma preferido del sistema: en Linux, de `LANGUAGE`, `LC_ALL`, `LC_MESSAGES` y `LANG`; en Windows, de la
    /// lista de idiomas de la persona.
    pub fn del_sistema() -> Idioma {
        Idioma::de(sys_locale::get_locale().as_deref())
    }

    /// Lo que lleva su botón en la cabecera.
    pub fn sigla(self) -> &'static str {
        match self {
            Idioma::Es => "ES",
            Idioma::En => "EN",
        }
    }

    pub fn textos(self) -> &'static Textos {
        match self {
            Idioma::Es => &ES,
            Idioma::En => &EN,
        }
    }
}

/// Un grupo de textos; `campos` los da todos con su nombre, y no compila si se deja alguno.
macro_rules! grupo {
    ($(#[$doc:meta])* $nombre:ident { $($campo:ident),+ $(,)? }) => {
        $(#[$doc])*
        pub struct $nombre {
            $(pub $campo: &'static str,)+
        }

        impl $nombre {
            pub fn campos(&self) -> Vec<(&'static str, &'static str)> {
                let Self { $($campo),+ } = self;
                vec![$((stringify!($campo), *$campo)),+]
            }
        }
    };
}

grupo!(TextosCabecera {
    idioma,
    idioma_es,
    idioma_en,
});

grupo!(
    /// El aviso cuando la ventana no se puede abrir (`sin_gpu.rs`).
    TextosSinGpu { causa, a_mano }
);

pub struct Textos {
    pub cabecera: TextosCabecera,
    pub sin_gpu: TextosSinGpu,
}

impl Textos {
    /// Cada texto como `(grupo.campo, texto)`; no compila si se deja algún grupo.
    pub fn todos(&self) -> Vec<(String, &'static str)> {
        let Self { cabecera, sin_gpu } = self;
        [
            ("cabecera", cabecera.campos()),
            ("sin_gpu", sin_gpu.campos()),
        ]
        .into_iter()
        .flat_map(|(grupo, campos)| {
            campos
                .into_iter()
                .map(move |(campo, texto)| (format!("{grupo}.{campo}"), texto))
        })
        .collect()
    }
}

/// Rellena los `{hueco}` de un texto; un hueco sin valor se queda como está. Un valor no se vuelve a rellenar.
pub fn rellenar(texto: &str, valores: &[(&str, &str)]) -> String {
    let mut salida = String::new();
    let mut resto = texto;
    while let Some(abre) = resto.find('{') {
        salida.push_str(&resto[..abre]);
        resto = &resto[abre..];
        let hallado = valores.iter().find_map(|(nombre, valor)| {
            let sigue = resto[1..].strip_prefix(*nombre)?.strip_prefix('}')?;
            Some((*valor, sigue))
        });
        match hallado {
            Some((valor, sigue)) => {
                salida.push_str(valor);
                resto = sigue;
            }
            None => {
                salida.push('{');
                resto = &resto[1..];
            }
        }
    }
    salida.push_str(resto);
    salida
}

pub const ES: Textos = Textos {
    cabecera: TextosCabecera {
        idioma: "Idioma",
        idioma_es: "Español",
        idioma_en: "English",
    },
    sin_gpu: TextosSinGpu {
        causa: "La ventana no se puede abrir. Puede que no haya una GPU utilizable, que su controlador falle o que el sistema no permita crear la ventana.",
        a_mano: "Puedes instalar Galivelop IG a mano: {enlace}",
    },
};

pub const EN: Textos = Textos {
    cabecera: TextosCabecera {
        idioma: "Language",
        idioma_es: "Español",
        idioma_en: "English",
    },
    sin_gpu: TextosSinGpu {
        causa: "The window cannot open. There may be no usable GPU, its driver may be failing, or the system may not allow creating the window.",
        a_mano: "You can install Galivelop IG by hand: {enlace}",
    },
};
