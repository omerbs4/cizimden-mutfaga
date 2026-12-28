#!/bin/sh
# PNG kareleri site için webp'ye çevirir: sh pack.sh <render klasörü>
H="$1"; O="$(dirname "$0")/../public/img"; mkdir -p "$O/ex"
f() { ffmpeg -loglevel error -y "$@"; }
f -i "$H/table-bg.png" -c:v libwebp -quality 84 "$O/table-bg.webp" &
f -i "$H/table-fg.png" -vf scale=2560:-1 -c:v libwebp -quality 84 -pix_fmt yuva420p "$O/table-fg.webp" &
f -i "$H/plan.png" -vf scale=1800:-1 -c:v libwebp -quality 82 "$O/plan.webp" &
for c in ceviz beyaz adacayi petrol; do f -i "$H/final-$c.png" -c:v libwebp -quality 92 "$O/final-$c.webp" & done
wait
f -i "$H/final-ceviz.png" -vf "crop=200:160:420:420" -c:v libwebp -quality 80 "$O/sw-ceviz.webp"
# masa.webp ve door-usta.webp: açılış sahnesinin ekran görüntüsü (çizim dahil)
python -X utf8 -I "$(dirname "$0")/data.py" "$H/data.png" "$O/data.webp"
cp "$H/lines.json" "$H/explode.json" "$O/"
for i in $(seq -w 0 63); do f -i "$H/ex-0$i.png" -c:v libwebp -quality 78 -pix_fmt yuva420p "$O/ex/0$i.webp"; done
du -sh "$O" "$O/ex"; ls -la "$O"
