from PIL import Image, ImageDraw, ImageFont
import sys

PANEL_W, PANEL_H = 1200, 800
GAP = 24
LABEL_H = 84
BORDER = (191, 191, 191)
FONT_PATH = r"C:\Windows\Fonts\msyh.ttc"

def main(paths, labels, out):
    font = ImageFont.truetype(FONT_PATH, 44)
    width = PANEL_W * len(paths) + GAP * (len(paths) - 1)
    canvas = Image.new("RGB", (width, PANEL_H + LABEL_H), "white")
    draw = ImageDraw.Draw(canvas)
    for i, (p, label) in enumerate(zip(paths, labels)):
        im = Image.open(p).convert("RGB")
        im = im.resize((PANEL_W, PANEL_H), Image.LANCZOS)
        x = i * (PANEL_W + GAP)
        canvas.paste(im, (x, 0))
        draw.rectangle([x, 0, x + PANEL_W - 1, PANEL_H - 1], outline=BORDER, width=2)
        text = f"({chr(97+i)}) {label}"
        box = draw.textbbox((0, 0), text, font=font)
        draw.text((x + (PANEL_W - (box[2] - box[0])) / 2, PANEL_H + 14), text,
                  font=font, fill=(51, 51, 51))
    canvas.save(out, dpi=(300, 300))
    print(out, canvas.size)

if __name__ == "__main__":
    main(sys.argv[1:4], ["风机叶片", "储罐外壁", "玻璃幕墙"], sys.argv[4])
