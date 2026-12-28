# Açılma haritası: R sıra, G yükseklik, B derinlik (6 bit). Kayıpsız webp.
import sys
from PIL import Image
r, g, b = Image.open(sys.argv[1]).convert('RGB').split()
Image.merge('RGB', (r, g.point(lambda v: v & ~1), b.point(lambda v: (v >> 2) << 2))).save(sys.argv[2], lossless=True, quality=100, method=6)
