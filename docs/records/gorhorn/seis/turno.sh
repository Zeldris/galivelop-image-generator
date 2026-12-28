# turno.sh clave:pedido.json ... : genera cada imagen en el turno que reparta gvrun (su cola), sin esperas propias.
# Plaza de CPU con gvrun hold; la GPU la pide el trabajador de gvig.
A=~/.local/share/gvig/projects/tarkor/orders/video
for x in "$@"; do k=${x%%:*}; n=0
  until ls $A/$k/@panorama/attempts/q*.raw.png >/dev/null 2>&1; do
    [ $n -ge 4 ] && { echo "$k: 4 intentos caidos"; break; }
    echo "$(date +%H:%M) en la cola de gvrun: $k"
    PLAZO=1500 INTENTOS=1 gvrun hold cpu --timeout 21600 --app gvig -- bash ~/.cache/gvt/gorhorn2/insiste.sh $k ${x##*:}; r=$?
    case $r in 75) ;; 125|126|127) echo "gvrun fallo: $r"; exit $r;; *) n=$((n+1));; esac
  done
done; echo "tanda acabada"
