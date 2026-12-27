# lote.sh clave:pedido.json ... : uno detras de otro
for x in "$@"; do bash ~/.cache/gvt/gorhorn2/insiste.sh ${x%%:*} ${x##*:}; done
