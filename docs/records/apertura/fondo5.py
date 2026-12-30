# P-hrfeqw: fondo, intento 3 (fondo-5 = 7/10: chozas bien, pero en fila y repetidas; aros sueltos y tipis, quiza por nombrarlos en el prompt)
import os, json
G=os.path.expanduser('~/.cache/gvt/gorhorn2/')
d=json.load(open(G+'mak4-a.json'))
p=d['prompt'].replace(" No tipis, no pointed cone tents, no white arches.","")
p+=" The village is a dense crowded settlement several rows deep, dozens of huts of very different sizes overlapping one another, a large chieftain hut in the middle, some huts collapsed with broken ribs, irregular fires, one great mass of smoke."
d.update(prompt=p,key='video/mak5-a',seed=9972)
json.dump(d,open(G+'mak5-a.json','w'),indent=1)
