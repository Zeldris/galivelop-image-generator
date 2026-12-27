# insiste.sh <clave> <pedido.json> : espera el resultado; si cae por memoria, lo reencarga con memoria libre (4 intentos; arranca con mas de 7300 MB libres durante un minuto)
cd ~/Desktop/Desarrollos/galivelop-image-generator
A=~/.local/share/gvig/projects/tarkor/orders/video/$1/@panorama/attempts; n=0; fin=$((SECONDS+${PLAZO:-21600})); bien=0
while [ $SECONDS -lt $fin ]; do
  if ls $A/q*.raw.png >/dev/null 2>&1; then echo "$1 listo: $(ls $A/q*.raw.png)"; exit 0; fi
  if ! python3 -m gvig queue list 2>/dev/null | grep -E "/$1 @" | grep -qE '^#[0-9]+ (queued|running|paused)'; then
    [ $n -ge ${INTENTOS:-4} ] && { echo "$1: intentos agotados"; exit 1; }
    libre=$(awk '/MemAvailable/{print int($2/1024)}' /proc/meminfo)
    if [ $libre -gt 7300 ]; then bien=$((bien+1)); else bien=0; fi
    if [ $bien -ge 4 ] && ! pgrep -f 'gvig/engine/.*/sd-cli' >/dev/null; then
      bien=0; n=$((n+1)); id=$(python3 -m gvig order submit --no-draft --model zimage-turbo-q6 tarkor ~/.cache/gvt/gorhorn2/$2 2>&1 | grep -oE 'entradas: [0-9]+' | grep -oE '[0-9]+$'); python3 -m gvig queue move $id top; echo "$1 intento $n: #$id"
    fi
  fi
  sleep 15
done; echo "$1: sin tiempo"; exit 1
