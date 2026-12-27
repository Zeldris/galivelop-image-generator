# turno.sh clave:pedido.json ... : cede la maquina. Antes de cada imagen espera a que gvrun lleve CALMA segundos (600) sin nadie
# con plaza ni esperando (cpu y gpu); entonces genera UNA con su plaza de CPU (gvrun hold); la GPU la pide el trabajador de gvig.
libre(){ gvrun status --json 2>/dev/null | python3 -c "
import sys,json
try: r=json.load(sys.stdin)['resources']
except Exception: sys.exit(2)
sys.exit(any(x['waits'] for x in r.values()) or any(s['busy'] for s in r['cpu']['slots']) or r['gpu']['busy'])"; }
calma(){ local t=$SECONDS; while [ $((SECONDS-t)) -lt ${CALMA:-600} ]; do libre || t=$SECONDS; sleep 20; done; }
A=~/.local/share/gvig/projects/tarkor/orders/video
for x in "$@"; do k=${x%%:*}; n=0
  until ls $A/$k/@panorama/attempts/q*.raw.png >/dev/null 2>&1; do
    [ $n -ge 4 ] && { echo "$k: 4 intentos caidos"; break; }
    calma; echo "$(date +%H:%M) maquina libre: $k"
    PLAZO=1500 INTENTOS=1 gvrun hold cpu --timeout 60 --app gvig -- bash ~/.cache/gvt/gorhorn2/insiste.sh $k ${x##*:}; r=$?
    [ $r = 75 ] || n=$((n+1))
  done
done; echo "tanda acabada"
