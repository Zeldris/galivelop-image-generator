# turno.sh clave:pedido.json ... : genera cada imagen en el turno que reparta gvrun (su cola), sin esperas propias.
# Plaza de CPU con gvrun hold; la GPU la pide el trabajador de gvig.
# Paso 0 de Tarkor: cada clave lleva <clave>.ref al lado del pedido, con la ruta de la imagen del juego (o ya aprobada) que usa como referencia,
# o «persona: <lo que dijo>» si el juego no la tiene y se le pregunto. Sin eso no se pinta. Una ruta por linea.
for x in "$@"; do r=~/.cache/gvt/gorhorn2/${x%%:*}.ref
  [ -s "$r" ] || { echo "${x%%:*}: falta $r. Busca su imagen en el juego de Tarkor; si no hay, pregunta a la persona. No se inventa."; exit 3; }
  while IFS= read -r l; do case "$l" in ""|"persona: "?*) ;; *) [ -f "$l" ] || { echo "${x%%:*}: la referencia no existe: $l"; exit 3; };; esac; done < "$r"
done
A=~/.local/share/gvig/projects/tarkor/orders/video
for x in "$@"; do k=${x%%:*}; n=0
  until ls $A/$k/@*/attempts/q*.png >/dev/null 2>&1; do
    [ $n -ge 4 ] && { echo "$k: 4 intentos caidos"; break; }
    echo "$(date +%H:%M) en la cola de gvrun: $k"
    PLAZO=1500 INTENTOS=1 gvrun hold cpu --timeout 21600 --app gvig -- bash ~/.cache/gvt/gorhorn2/insiste.sh $k ${x##*:}; r=$?
    case $r in 75) ;; 125|126|127) echo "gvrun fallo: $r"; exit $r;; *) n=$((n+1));; esac
  done
done; echo "tanda acabada"
