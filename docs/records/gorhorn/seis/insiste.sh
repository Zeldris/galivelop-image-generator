# insiste.sh <clave> <pedido.json> : espera el resultado; si cae por memoria, lo reencarga con memoria libre (4 intentos; sin esperas propias de calma: los turnos los da gvrun)
cd ~/Desktop/Desarrollos/galivelop-image-generator
A=~/.local/share/gvig/projects/tarkor/orders/video/$1/@panorama/attempts; n=0; fin=$((SECONDS+${PLAZO:-21600}))
while [ $SECONDS -lt $fin ]; do
  if ls $A/q*.raw.png >/dev/null 2>&1; then echo "$1 listo: $(ls $A/q*.raw.png)"; exit 0; fi
  if ! python3 -m gvig queue list 2>/dev/null | grep -E "/$1 @" | grep -qE '^#[0-9]+ (queued|running|paused)'; then
    [ $n -ge ${INTENTOS:-4} ] && { echo "$1: intentos agotados"; exit 1; }
    if ! pgrep -f 'gvig/engine/.*/sd-cli' >/dev/null; then
      n=$((n+1)); id=$(python3 -m gvig order submit --no-draft --model ${MODELO:-zimage-turbo-q6} tarkor ~/.cache/gvt/gorhorn2/$2 2>&1 | grep -oE 'entradas: [0-9]+' | grep -oE '[0-9]+$'); python3 -m gvig queue move $id top; echo "$1 intento $n: #$id"
    fi
  fi
  sleep 15
done; echo "$1: sin tiempo"; exit 1
