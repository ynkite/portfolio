"""캡처 여러 장을 한 장에 모은다: sheet.py 결과.png 열수 칸너비 파일..."""
import sys
from PIL import Image, ImageDraw
out, cols, W, files = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4:]
ims = [Image.open(f).convert("RGB") for f in files]
H = max(round(im.height * W / im.width) for im in ims)
rows = (len(ims) + cols - 1) // cols
sh = Image.new("RGB", (cols * (W + 6) + 6, rows * (H + 22) + 6), "#444")
d = ImageDraw.Draw(sh)
for i, (im, f) in enumerate(zip(ims, files)):
    im = im.resize((W, round(im.height * W / im.width)), Image.LANCZOS)
    x, y = 6 + (i % cols) * (W + 6), 6 + (i // cols) * (H + 22)
    sh.paste(im, (x, y + 16))
    d.text((x, y + 2), f.replace("\\", "/").split("/")[-1], fill="#fff")
sh.save(out)
print(out, sh.size)
