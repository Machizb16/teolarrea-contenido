#!/bin/bash
# Renderiza los fotogramas clave que falten de todas las tomas (se puede parar y seguir). Uso: render_todo.sh CARPETA [libros...]
D=$1; shift; mkdir -p $D; AQUI=$(dirname "$(readlink -f "$0")")
for c in a b; do for b in ${@:-nosotros nadie abras mires creas elijas leas hiper cuenta tequiero}; do
  F=""; for k in 0 12 24 36 48 60 72 84 96 108 120; do [ -s $D/${b}_${c}_$(printf %04d $k).jpg ] || F="$F,$k"; done
  [ -z "$F" ] && continue
  if [ $c = a ]; then R="1080 1920 16"; else R="810 1440 14"; fi
  python3 $AQUI/escena.py $b $c $R ${F#,} $D/${b}_${c}_ 2>&1 | grep "^FRAME\|Error:"
done; done; echo HECHO
