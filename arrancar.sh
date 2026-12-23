#!/usr/bin/env bash
# arrancar.sh: abre la interfaz de gvig en el navegador (arranca el servicio si no está en marcha).
# Uso: ./arrancar.sh  (o doble clic en el gestor de archivos, «Ejecutar en terminal»)
# Opens the gvig UI in the browser, starting the local service if needed.
set -euo pipefail
cd "$(cd "$(dirname "$0")" && pwd)"

# Las carpetas las elige gvig (~/.config/gvig y ~/.local/share/gvig, o las viejas de gimg hasta que se muevan);
# solo se pasan las que fije GVIG_* o GIMG_*. Desde el sandbox de VS Code (flatpak), XDG apunta dentro del sandbox
# (~/.var/app/...): sin GVIG_*/GIMG_*, se vuelve a la base de una terminal normal para que gvig use las mismas
# carpetas (y las mueva a las nuevas igual).
if [ -n "${GVIG_CONFIG_HOME:-${GIMG_CONFIG_HOME:-}}" ]; then
  export GVIG_CONFIG_HOME="${GVIG_CONFIG_HOME:-$GIMG_CONFIG_HOME}"
elif [[ "${XDG_CONFIG_HOME:-}" == */.var/app/* ]]; then
  export XDG_CONFIG_HOME="$HOME/.config"
fi
if [ -n "${GVIG_DATA_HOME:-${GIMG_DATA_HOME:-}}" ]; then
  export GVIG_DATA_HOME="${GVIG_DATA_HOME:-$GIMG_DATA_HOME}"
elif [[ "${XDG_DATA_HOME:-}" == */.var/app/* ]]; then
  export XDG_DATA_HOME="$HOME/.local/share"
fi

if ! command -v python3 >/dev/null 2>&1; then
  echo "arrancar.sh: hace falta python3 (3.10 o más nuevo)" >&2
  exit 1
fi
exec python3 -m gvig ui "$@"
