# Açılma haritası: R sıra, G yükseklik, B derinlik (5 bit). Kayıpsız webp.
import sys
from PIL import Image
r, g, b = Image.open(sys.argv[1]).convert('RGB').resize((1600, 900), Image.NEAREST).split()
Image.merge('RGB', (r, g.point(lambda v: v & ~3), b.point(lambda v: (v >> 3) << 3))).save(sys.argv[2], lossless=True, quality=100, method=6)
