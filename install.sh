#!/bin/sh
# install.sh: instala gvig sin clonar el repositorio: descarga la release de GitHub, comprueba su sha256 con SHA256SUMS
# antes de extraer nada, deja la aplicación en <datos>/app (`gvig app install`) y luego el motor y los modelos
# (`instalar.sh`). Asset de cada release. Installs gvig without cloning: downloads the GitHub release, checks its sha256
# against SHA256SUMS before extracting, installs the app (`gvig app install`) and then the engine and models.
#
# Uso / Usage:
#   curl -fsSL https://github.com/Zeldris/galivelop-image-generator/releases/latest/download/install.sh | sh
#   sh install.sh [--version X.Y.Z] [--no-engine] [--with <id>]...
#
#   --version X.Y.Z    esa release en vez de la última / that release instead of the latest
#   --no-engine        solo la aplicación: sin motor ni modelos / only the app: no engine or models
#   --with <id>        añade otro modelo del catálogo (repetible) / adds another catalog model (repeatable)
#
# Hace falta / Needs: sh, curl o wget, tar, sha256sum o shasum, mktemp y python3 (3.10+); con motor, también bash,
# curl y unzip. Si la descarga se corta, no se ejecuta nada: todo el trabajo está en `main`, que se llama en la última
# línea dentro de `{ ...; }` (cortada en cualquier punto, es un error de sintaxis y no una llamada sin argumentos).
# If the download is cut short nothing runs: all the work is in `main`, called on the last line inside `{ ...; }` (cut
# anywhere, it is a syntax error, not a call without arguments).
#
# GVIG_RELEASE_BASE: SOLO PARA TESTS. Sustituye https://github.com/Zeldris/galivelop-image-generator/releases (el
# servidor de los tests la apunta a uno local, y entonces se admite http); si está puesta, la salida lo avisa con
# «MODO DE PRUEBA». TESTS ONLY: replaces that base URL; the tests point it at a local server, and then plain http is
# accepted; when it is set the output says «TEST MODE».
#
# Pasos / Steps: la release se baja a una carpeta temporal que se borra al salir; el tar.gz se descarta si su sha256 no
# es el de SHA256SUMS o si trae rutas absolutas, `..` o enlaces; la instalación la hace `gvig app install` del propio
# tar.gz (no se reimplementa aquí) y el motor, `instalar.sh --skip-launcher` (el lanzador es el de `gvig app install`).
# SHA256SUMS viene del mismo sitio que el tar.gz: protege de descargas corruptas, no de una release manipulada.

REPO_URL="https://github.com/Zeldris/galivelop-image-generator/releases"
ARCHIVE_PREFIX="galivelop-image-generator"

case "${GVIG_LANG:-${GIMG_LANG:-${LC_ALL:-${LC_MESSAGES:-${LANG:-}}}}}" in
  es*) LANG_UI=es ;;
  *) LANG_UI=en ;;
esac

# say "<texto es>" "<text en>"
say() {
  if [ "$LANG_UI" = es ]; then printf '%s\n' "$1"; else printf '%s\n' "$2"; fi
}

die() {
  if [ "$LANG_UI" = es ]; then printf 'install.sh: %s\n' "$1" >&2; else printf 'install.sh: %s\n' "$2" >&2; fi
  exit 1
}

have() {
  command -v "$1" >/dev/null 2>&1
}

cleanup() {
  if [ -n "${WORK:-}" ]; then rm -rf "$WORK"; fi
}

# fetch <url> <destino>: curl o wget, con reintentos; solo https salvo con GVIG_RELEASE_BASE.
fetch() {
  if have curl; then
    if [ -n "${GVIG_RELEASE_BASE:-}" ]; then
      curl -fsSL --retry 3 -o "$2" "$1" </dev/null
    else
      curl -fsSL --proto '=https' --tlsv1.2 --retry 3 -o "$2" "$1" </dev/null
    fi
  else
    if [ -n "${GVIG_RELEASE_BASE:-}" ]; then
      wget -q -t 3 -O "$2" "$1" </dev/null
    else
      wget -q -t 3 --https-only -O "$2" "$1" </dev/null
    fi
  fi
}

sha_of() { # sha_of <archivo>
  if [ "$SHA_TOOL" = sha256sum ]; then
    sha256sum "$1" | awk '{ print $1 }'
  else
    shasum -a 256 "$1" | awk '{ print $1 }'
  fi
}

# El uso va en el propio script: con `curl ... | sh`, $0 es `sh` y no hay archivo que leer.
usage() {
  printf '%s\n' "Uso / Usage:" \
    "  curl -fsSL $REPO_URL/latest/download/install.sh | sh" \
    "  sh install.sh [--version X.Y.Z] [--no-engine] [--with <id>]..." \
    "" \
    "  --version X.Y.Z    esa release en vez de la última / that release instead of the latest" \
    "  --no-engine        solo la aplicación: sin motor ni modelos / only the app: no engine or models" \
    "  --with <id>        añade otro modelo del catálogo (repetible) / adds another catalog model (repeatable)"
}

main() {
  VERSION=""
  NO_ENGINE=0
  WITH=""
  WORK=""
  while [ $# -gt 0 ]; do
    case "$1" in
      --version)
        [ $# -ge 2 ] || die "--version necesita una versión (X.Y.Z)" "--version needs a version (X.Y.Z)"
        VERSION=${2#v}
        shift
        ;;
      --no-engine) NO_ENGINE=1 ;;
      --with)
        [ $# -ge 2 ] || die "--with necesita un id de modelo" "--with needs a model id"
        case "$2" in
          '' | *[!0-9A-Za-z._-]*) die "id de modelo no válido en --with: $2" "invalid model id in --with: $2" ;;
        esac
        WITH="$WITH $2"
        shift
        ;;
      -h | --help)
        usage
        return 0
        ;;
      *) die "opción desconocida: $1 (mira --help)" "unknown option: $1 (see --help)" ;;
    esac
    shift
  done
  if [ -n "$VERSION" ]; then
    printf '%s\n' "$VERSION" | grep -Eq '^[0-9]+\.[0-9]+\.[0-9]+(-[0-9A-Za-z.]+)?$' ||
      die "versión no válida: $VERSION (se espera X.Y.Z)" "invalid version: $VERSION (expected X.Y.Z)"
  fi
  if [ "$NO_ENGINE" = 1 ] && [ -n "$WITH" ]; then
    die "--with no tiene sentido con --no-engine (los modelos van con el motor)" \
      "--with makes no sense with --no-engine (models come with the engine)"
  fi

  # ---- 1. Requisitos --------------------------------------------------------------------------------------
  if ! have python3 || ! python3 -c 'import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)' </dev/null; then
    die "hace falta Python 3.10 o más (python3); instálalo con el gestor de tu sistema" \
      "Python 3.10 or newer (python3) is required; install it with your system package manager"
  fi
  have tar || die "falta tar" "tar is missing"
  have mktemp || die "falta mktemp" "mktemp is missing"
  have awk || die "falta awk" "awk is missing"
  have grep || die "falta grep" "grep is missing"
  if ! have curl && ! have wget; then
    die "falta curl (o wget); instálalo con el gestor de tu sistema" \
      "curl (or wget) is missing; install it with your system package manager"
  fi
  if have sha256sum; then
    SHA_TOOL=sha256sum
  elif have shasum; then
    SHA_TOOL=shasum
  else
    die "falta sha256sum (o shasum); instala coreutils (o perl) con el gestor de tu sistema" \
      "sha256sum (or shasum) is missing; install coreutils (or perl) with your system package manager"
  fi
  if [ "$NO_ENGINE" = 0 ]; then
    for tool in bash curl unzip; do
      have "$tool" || die "falta $tool, que hace falta para el motor (o usa --no-engine)" \
        "$tool is missing and the engine needs it (or use --no-engine)"
    done
  fi

  BASE=${GVIG_RELEASE_BASE:-$REPO_URL}
  BASE=${BASE%/}
  if [ -n "${GVIG_RELEASE_BASE:-}" ]; then
    say "MODO DE PRUEBA: GVIG_RELEASE_BASE=$BASE sustituye a GitHub (solo para tests; se admite http)." \
      "TEST MODE: GVIG_RELEASE_BASE=$BASE replaces GitHub (tests only; plain http is accepted)."
  fi
  if [ -n "$VERSION" ]; then
    URL_DIR="$BASE/download/v$VERSION"
  else
    URL_DIR="$BASE/latest/download"
  fi

  WORK=$(mktemp -d "${TMPDIR:-/tmp}/gvig-install.XXXXXX") || die "no se pudo crear una carpeta temporal" "could not create a temporary folder"
  trap cleanup EXIT
  trap 'exit 130' INT
  trap 'exit 143' TERM
  trap 'exit 129' HUP

  # ---- 2. Qué release y su sha256 ------------------------------------------------------------------------
  say "[1/4] Buscando la release (${VERSION:-la última})..." "[1/4] Looking up the release (${VERSION:-the latest})..."
  fetch "$URL_DIR/SHA256SUMS" "$WORK/SHA256SUMS" ||
    die "no se pudo descargar $URL_DIR/SHA256SUMS" "could not download $URL_DIR/SHA256SUMS"
  LINES=$(awk -v prefix="$ARCHIVE_PREFIX" '{
    name = $2; sub(/^\*/, "", name)
    if (NF == 2 && length($1) == 64 && $1 !~ /[^0-9a-fA-F]/ && index(name, prefix "-v") == 1 && name ~ /\.tar\.gz$/ && name !~ /\//) print $1, name
  }' "$WORK/SHA256SUMS")
  COUNT=$(printf '%s\n' "$LINES" | grep -c . || true)
  [ "$COUNT" = 1 ] || die "SHA256SUMS debe nombrar exactamente un $ARCHIVE_PREFIX-vX.Y.Z.tar.gz (tiene $COUNT)" \
    "SHA256SUMS must list exactly one $ARCHIVE_PREFIX-vX.Y.Z.tar.gz (it has $COUNT)"
  EXPECTED=$(printf '%s' "$LINES" | awk '{ print tolower($1) }')
  NAME=$(printf '%s' "$LINES" | awk '{ print $2 }')
  VER=${NAME#"$ARCHIVE_PREFIX"-v}
  VER=${VER%.tar.gz}
  printf '%s\n' "$VER" | grep -Eq '^[0-9]+\.[0-9]+\.[0-9]+(-[0-9A-Za-z.]+)?$' ||
    die "SHA256SUMS trae un nombre de archivo raro: $NAME" "SHA256SUMS lists an odd file name: $NAME"
  if [ -n "$VERSION" ] && [ "$VER" != "$VERSION" ]; then
    die "SHA256SUMS es de la versión $VER, no de la pedida ($VERSION)" "SHA256SUMS is for version $VER, not the requested $VERSION"
  fi

  # ---- 3. Descarga, sha256 y extracción ------------------------------------------------------------------
  say "[2/4] Descargando $NAME..." "[2/4] Downloading $NAME..."
  fetch "$URL_DIR/$NAME" "$WORK/$NAME" ||
    die "no se pudo descargar $URL_DIR/$NAME" "could not download $URL_DIR/$NAME"
  ACTUAL=$(sha_of "$WORK/$NAME")
  [ "$ACTUAL" = "$EXPECTED" ] || die "el sha256 de $NAME no cuadra con SHA256SUMS (esperado $EXPECTED, obtenido $ACTUAL); no se ha extraído nada" \
    "the sha256 of $NAME does not match SHA256SUMS (expected $EXPECTED, got $ACTUAL); nothing was extracted"
  tar -tzf "$WORK/$NAME" >"$WORK/names" 2>/dev/null </dev/null ||
    die "$NAME no es un tar.gz válido" "$NAME is not a valid tar.gz"
  [ -s "$WORK/names" ] || die "$NAME está vacío" "$NAME is empty"
  if grep -Eq '^/|(^|/)\.\.(/|$)|\\' "$WORK/names"; then
    die "$NAME trae rutas absolutas o con \`..\`; no se extrae" "$NAME has absolute or \`..\` paths; not extracting"
  fi
  TOP="$ARCHIVE_PREFIX-v$VER"
  awk -v top="$TOP" '{ split($0, part, "/"); if (part[1] != top) bad = 1 } END { exit bad }' "$WORK/names" ||
    die "$NAME trae archivos fuera de $TOP/; no se extrae" "$NAME has files outside $TOP/; not extracting"
  tar -tvzf "$WORK/$NAME" 2>/dev/null </dev/null | cut -c1 | grep -qv '^[-d]' &&
    die "$NAME trae enlaces o archivos especiales; no se extrae" "$NAME has links or special files; not extracting"
  mkdir "$WORK/src"
  tar -xzf "$WORK/$NAME" -C "$WORK/src" </dev/null || die "no se pudo extraer $NAME" "could not extract $NAME"
  CODE="$WORK/src/$TOP"
  # Una release anterior a 0.15.0 trae el paquete `gimg` en vez de `gvig`. A release before 0.15.0 brings `gimg`.
  if [ -f "$CODE/gvig/__main__.py" ]; then MODULE=gvig
  elif [ -f "$CODE/gimg/__main__.py" ]; then MODULE=gimg
  else die "$NAME no trae gvig/__main__.py" "$NAME has no gvig/__main__.py"
  fi

  # ---- 4. Aplicación, motor y modelos --------------------------------------------------------------------
  say "[3/4] Instalando la aplicación $VER..." "[3/4] Installing the app $VER..."
  if ! (cd "$CODE" && PYTHONPATH="$CODE" PYTHONDONTWRITEBYTECODE=1 python3 -m "$MODULE" app install --version "$VER" </dev/null); then
    die "falló \`$MODULE app install\`; no se ha tocado el motor ni los modelos" "\`$MODULE app install\` failed; the engine and models were not touched"
  fi
  if [ "$NO_ENGINE" = 1 ]; then
    say "[4/4] Sin motor ni modelos (--no-engine)." "[4/4] No engine or models (--no-engine)."
  else
    say "[4/4] Motor y modelos..." "[4/4] Engine and models..."
    # Cada --with, como argumento propio: instalar.sh los une con el catálogo.
    set -- --skip-launcher
    for model in $WITH; do set -- "$@" --with "$model"; done
    if ! (cd "$CODE" && PYTHONDONTWRITEBYTECODE=1 bash "$CODE/instalar.sh" "$@" </dev/null); then
      die "la aplicación está instalada, pero falló el motor o los modelos; repite con \`sh install.sh --version $VER\` (reanuda lo descargado)" \
        "the app is installed, but the engine or models failed; retry with \`sh install.sh --version $VER\` (it resumes what was downloaded)"
    fi
  fi
  say "Hecho: $MODULE $VER instalado. Prueba \`$MODULE doctor\`." "Done: $MODULE $VER installed. Try \`$MODULE doctor\`."
}

{ main "$@"; }
