//! Versiones `X.Y.Z[-pre]`, con el mismo orden que `gvig/appinstall.py` (`_version_key`).

use std::cmp::Ordering;

/// Un trozo de la parte previa: los números se comparan como enteros (`rc2` < `rc10`) y van antes que las letras.
#[derive(Debug, PartialEq, Eq, PartialOrd, Ord)]
enum Trozo {
    Numero(u64),
    Texto(String),
}

#[derive(Debug, PartialEq, Eq)]
struct Clave {
    numeros: [u64; 3],
    previa: Option<Vec<Trozo>>,
}

impl Ord for Clave {
    fn cmp(&self, otra: &Self) -> Ordering {
        self.numeros
            .cmp(&otra.numeros)
            .then_with(|| match (&self.previa, &otra.previa) {
                (None, None) => Ordering::Equal,
                (None, Some(_)) => Ordering::Greater,
                (Some(_), None) => Ordering::Less,
                (Some(a), Some(b)) => a.cmp(b),
            })
    }
}

impl PartialOrd for Clave {
    fn partial_cmp(&self, otra: &Self) -> Option<Ordering> {
        Some(self.cmp(otra))
    }
}

fn clave(version: &str) -> Option<Clave> {
    let (base, previa) = match version.split_once('-') {
        Some((base, previa)) => (base, Some(previa)),
        None => (version, None),
    };
    let mut numeros = [0u64; 3];
    let mut partes = base.split('.');
    for numero in &mut numeros {
        let parte = partes.next()?;
        if !parte.bytes().all(|b| b.is_ascii_digit()) {
            return None;
        }
        *numero = parte.parse().ok()?;
    }
    if partes.next().is_some() {
        return None;
    }
    let previa = match previa {
        None => None,
        Some("") => return None,
        Some(p) if !p.bytes().all(|b| b.is_ascii_alphanumeric() || b == b'.') => return None,
        Some(p) => Some(trozos(p)),
    };
    Some(Clave { numeros, previa })
}

fn trozos(texto: &str) -> Vec<Trozo> {
    let mut resto = texto;
    let mut salida = Vec::new();
    while let Some(primero) = resto.chars().next() {
        let digitos = primero.is_ascii_digit();
        let fin = resto
            .find(|c: char| c.is_ascii_digit() != digitos)
            .unwrap_or(resto.len());
        let (trozo, sigue) = resto.split_at(fin);
        salida.push(match trozo.parse() {
            Ok(n) if digitos => Trozo::Numero(n),
            _ => Trozo::Texto(trozo.to_string()),
        });
        resto = sigue;
    }
    salida
}

/// La versión de una etiqueta o de un texto (`v1.2.3` o `1.2.3`), sin la `v`; `None` si no es una versión.
pub fn normalizar(etiqueta: &str) -> Option<String> {
    let version = etiqueta.strip_prefix('v').unwrap_or(etiqueta);
    clave(version).map(|_| version.to_string())
}

/// Si `instalada` es igual o más nueva que `publicada`; `None` si alguna no es una versión.
pub fn al_dia(instalada: &str, publicada: &str) -> Option<bool> {
    Some(clave(instalada)? >= clave(publicada)?)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn la_etiqueta_vale_con_v_y_sin_ella() {
        assert_eq!(normalizar("v1.2.3").as_deref(), Some("1.2.3"));
        assert_eq!(normalizar("1.2.3-rc1").as_deref(), Some("1.2.3-rc1"));
        for mala in [
            "", "v", "1.2", "1.2.3.4", "1.2.x", "1.2.3-", "1.2.3\n", "vv1.2.3", "+1.2.3",
        ] {
            assert_eq!(normalizar(mala), None, "{mala:?}");
        }
    }

    #[test]
    fn al_dia_compara_por_orden_y_no_por_igualdad() {
        assert_eq!(al_dia("0.16.0", "0.16.0"), Some(true));
        assert_eq!(
            al_dia("0.16.0", "0.15.0"),
            Some(true),
            "más nueva que la publicada"
        );
        assert_eq!(al_dia("0.9.0", "0.10.0"), Some(false));
        assert_eq!(al_dia("1.0.0-rc2", "1.0.0-rc10"), Some(false));
        assert_eq!(al_dia("1.0.0-rc1", "1.0.0"), Some(false));
        assert_eq!(al_dia("1.0.0", "1.0.0-rc1"), Some(true));
        assert_eq!(al_dia("rara", "1.0.0"), None);
    }
}
