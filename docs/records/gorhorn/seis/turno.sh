# turno.sh clave:pedido.json ... : genera cada imagen en el turno que reparta gvrun (su cola), sin esperas propias.
# Plaza de CPU con gvrun hold; la GPU la pide el trabajador de gvig.
# Nada se pinta sin su ficha clara (docs/metodo/README.md): pedido, referencia, dudas contestadas y diseño.
# «orders» de la ficha nombra las claves que le pertenecen.
R=$(git -C "$(dirname "${BASH_SOURCE[0]}")" rev-parse --show-toplevel) || exit 3
for x in "$@"; do python3 "$R/docs/metodo/metodo.py" ready "${x%%:*}" || exit 3; done
A=~/.local/share/gvig/projects/tarkor/orders/video
for x in "$@"; do k=${x%%:*}; n=0
  ls $A/$k/@*/attempts/q*.png >/dev/null 2>&1 && echo "$k: ya tiene un intento; NO se pinta. Para repetirla, clave nueva."
  until ls $A/$k/@*/attempts/q*.png >/dev/null 2>&1; do
    [ $n -ge 4 ] && { echo "$k: 4 intentos caidos"; break; }
    echo "$(date +%H:%M) en la cola de gvrun: $k"
    PLAZO=1500 INTENTOS=1 gvrun hold cpu --timeout 21600 --app gvig -- bash ~/.cache/gvt/gorhorn2/insiste.sh $k ${x##*:}; r=$?
    case $r in 75) ;; 125|126|127) echo "gvrun fallo: $r"; exit $r;; *) n=$((n+1));; esac
  done
done; echo "tanda acabada"
