r"""產生 PWA 圖示：icons\ 下的 icon-192.png、icon-512.png、icon-maskable-512.png、apple-touch-icon.png。
用法：pip install pillow，然後 python gen_icons.py
配色取自網頁：主色紅 #e5482e、文字白 #fff、進度條黃 #ffd23f。
"""
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "icons")
RED, WHITE, YEL = (229, 72, 46), (255, 255, 255), (255, 210, 63)
FONTS = [r"C:\Windows\Fonts\ariblk.ttf", r"C:\Windows\Fonts\arialbd.ttf",
         "/System/Library/Fonts/Supplemental/Arial Black.ttf",
         "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]


def font(size):
    for p in FONTS:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default(size)


def draw(size, scale):
    """scale：內容佔畫面的比例（maskable 要縮在中間 80% 的安全區內）。"""
    S = size * 4  # 先畫大張再縮小，邊緣比較平滑
    im = Image.new("RGB", (S, S), RED)
    d = ImageDraw.Draw(im)
    c = S / 2
    f = font(int(S * 0.50 * scale))
    box = d.textbbox((0, 0), "20", font=f)
    w, h = box[2] - box[0], box[3] - box[1]
    bar_h, gap = S * 0.07 * scale, S * 0.06 * scale
    top = c - (h + gap + bar_h) / 2
    d.text((c - w / 2 - box[0], top - box[1]), "20", font=f, fill=WHITE)
    bw = S * 0.56 * scale
    y = top + h + gap
    d.rounded_rectangle((c - bw / 2, y, c + bw / 2, y + bar_h), radius=bar_h / 2, fill=YEL)
    return im.resize((size, size), Image.LANCZOS)


os.makedirs(OUT, exist_ok=True)
for name, size, scale in [("icon-192.png", 192, 1.0), ("icon-512.png", 512, 1.0),
                          ("icon-maskable-512.png", 512, 0.78), ("apple-touch-icon.png", 180, 0.92)]:
    draw(size, scale).save(os.path.join(OUT, name), optimize=True)
    print("ok", name)
