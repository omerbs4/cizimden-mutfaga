#!/bin/sh
# Tüm kareleri yeniden üretir: sh render_all.sh <geçici klasör>
B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"; O="$1"; mkdir -p "$O"
"$B" -b -P explode.py -- "$O" 960 40 64 1
"$B" -b -P table.py -- "$O" 3840 72
"$B" -b -P kitchen.py -- "$O" lines,data,final:ceviz,final:beyaz,final:adacayi,final:petrol,plan 2560 110
