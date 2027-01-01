#!/bin/bash
# Todas las bocas que hablan (unos 20 min con 2 núcleos). Uso: bash blender/bocas_todas.sh CARPETA
cd "$(dirname "$0")/.."
while read e c v; do python3 blender/bocas.py "$1" $e $c $v; done <<FIN
walter a walter
walter b walter
pareja a a
pareja a b
pareja b a
pareja b b
autobus a sara
autobus b sara
cena a el
cena a ella
cena b ella
cama a el
cama b el
lector a ella
lector b ella
familia a luis
familia a tomas
familia b luis
familia b tomas
forastero a julian
forastero a ines
forastero b ines
oraculo a elias
oraculo b marta
FIN
python3 blender/bocas.py "$1" montar
