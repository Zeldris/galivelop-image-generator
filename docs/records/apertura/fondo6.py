# P-hrfeqw: fondo, paso 2 de la escalera: dos bocetos FLUX que fijan la composición (fondo-6 = 7/10: colmillos en corona, chozas en fila).
# Luz: anochecer azul con una franja cálida, la de tarkor-2 aprobada (el niño ya está hecho con ella). Uno por semilla y encuadre.
import os, json
G=os.path.expanduser('~/.cache/gvt/gorhorn2/')
INI=("Live-action film still from a dark fantasy epic, 35mm film, real location, razor sharp. Dusk just after sunset, cold blue-grey sky with a thin dull orange band at the horizon, soft dim light. ")
FIN=(" Around the village, dry pasture and a small pond with reeds. Behind it, dark silhouettes of flat-topped red mesas. "
"Foreground in sharp detail: a wide clearing of bare red earth in the lower centre and right, with pebbles, low tufts of dry yellow grass and a few red rocks at the edges. "
"No people, no animals, no text, no towers, no pointed tents.")
A=("Eye level view across a wide grassy plain. Far away, along the middle of the frame, a very large tribal village burns: a hundred low rounded huts of dark hide and bone crowded together at random, different sizes, overlapping, several rows deep, "
"one big round hall in the centre, a broken stockade of wooden stakes around it. Fires of different sizes scattered among the huts, half the huts already collapsed and black, and one huge leaning wall of black smoke drifting to the left, lit orange from below. The village is small and distant, only a tenth of the height of the frame.")
B=("View from a low rise, looking slightly down on a wide grassy plain. Far away, a very large tribal village burns, spread over a gentle slope from the left edge to the right third: clusters of low rounded huts of dark hide and bone, some big, some tiny, packed irregularly with narrow lanes between them, "
"a great round hall on the highest point, gaps in a stockade of wooden stakes. The fire is strongest in the centre and dies out at the sides, where only black ribs and embers remain; several smoke columns join into one enormous dark cloud leaning to the left. The village is distant, small under a huge sky.")
for nom,t,s in(('fx6-a',A,9981),('fx6-b',B,9982)):
    json.dump({"profile":"panorama","prompt":INI+t+FIN,"key":"video/"+nom,"seed":s,"count":1},open(G+nom+'.json','w'),indent=1)
