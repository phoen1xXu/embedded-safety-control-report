from PIL import Image, ImageDraw, ImageFont
import os

W = 2400
GAP = 28
LABEL_H = 92
PAD = 14
BORDER = (176, 176, 176)
FONT = r"C:\Windows\Fonts\msyh.ttc"
BASE = r"E:\2609\嵌入式\大作业\图片\素材原始"
OUT = os.path.join(BASE, "插图_第3章")


def fit(im, cw, ch):
    s = min((cw - 2 * PAD) / im.width, (ch - 2 * PAD) / im.height)
    return im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)


def trim_white(im, tol=242):
    mask = im.convert("L").point(lambda v: 255 if v < tol else 0)
    box = mask.getbbox()
    if box:
        im = im.crop(box)
        pad = int(max(im.size) * 0.04)
        out = Image.new("RGB", (im.width + 2 * pad, im.height + 2 * pad), "white")
        out.paste(im, (pad, pad))
        return out
    return im


def tight_crop(im, threshold=160, pad_ratio=0.16):
    mask = im.convert("L").point(lambda v: 255 if v < threshold else 0)
    box = mask.getbbox()
    if box:
        im = im.crop(box)
        pad = int(max(im.size) * pad_ratio)
        out = Image.new("RGB", (im.width + 2 * pad, im.height + 2 * pad), "white")
        out.paste(im, (pad, pad))
        return out
    return im


def plate(rows, cell_w, cell_h, out_name, font_size=40):
    cols = max(len(r) for r in rows)
    width = cols * cell_w + (cols - 1) * GAP
    height = len(rows) * (cell_h + LABEL_H) + (len(rows) - 1) * GAP
    canvas = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(canvas)
    font = ImageFont.truetype(FONT, font_size)
    n = 0
    for ri, row in enumerate(rows):
        y = ri * (cell_h + LABEL_H + GAP)
        for ci, (path, label, box, mode) in enumerate(row):
            x = ci * (cell_w + GAP)
            im = Image.open(path).convert("RGB")
            if box:
                im = im.crop(box)
            if mode == "trim":
                im = trim_white(im)
            elif mode == "tight":
                im = tight_crop(im)
            im = fit(im, cell_w, cell_h)
            canvas.paste(im, (x + (cell_w - im.width) // 2, y + (cell_h - im.height) // 2))
            draw.rectangle([x, y, x + cell_w - 1, y + cell_h - 1], outline=BORDER, width=2)
            t = f"({chr(97 + n)}) {label}"
            n += 1
            b = draw.textbbox((0, 0), t, font=font)
            draw.text((x + (cell_w - (b[2] - b[0])) / 2, y + cell_h + 16), t,
                      font=font, fill=(51, 51, 51))
    canvas.save(os.path.join(OUT, out_name), dpi=(300, 300))
    print(out_name, canvas.size)


P = lambda *a: os.path.join(BASE, *a)

os.makedirs(OUT, exist_ok=True)

plate([
    [(P("3-21_真空泵", "3-21_真空泵_照片.png"), "真空泵实物", None, None),
     (P("3-21_真空泵", "3-23_真空泵_特性.png"), "泵流量-真空度特性", None, None)],
    [(P("3-24_吸盘", "3-24_吸盘_照片.png"), "波纹吸盘实物", None, "trim"),
     (P("3-24_吸盘", "3-26_吸盘_特性.png"), "吸盘吸力-真空度特性", None, None)],
], 1180, 900, "图3-18_真空泵与吸盘.png")

plate([[
    (P("3-29_压力", "3-29_压力_照片.png"), "真空压力传感器", None, "trim"),
    (P("3-31_称重", "3-31_称重_照片.jpg"), "称重传感器", None, "trim"),
    (P("3-33_IMU", "3-33_IMU_照片.jpg"), "姿态传感器", None, "tight"),
    (P("3-35_电流", "3-35_电流_照片.jpg"), "霍尔电流传感器", None, "tight"),
]], 570, 570, "图3-19_传感模块.png", font_size=36)

plate([[
    (P("3-37_OLED", "3-37_OLED_照片.jpg"), "OLED 显示屏", None, "trim"),
    (P("3-39_RS485", "3-39_ADM2483_照片.jpg"), "ADM2483 隔离收发器", None, "trim"),
    (P("3-41_WiFi", "3-41_WiFi_照片.jpg"), "ESP-12F 无线模块", None, "trim"),
]], 760, 760, "图3-20_人机交互与通信.png", font_size=36)

plate([
    [(P("3-43_电池", "3-43_电池_照片.png"), "锂电池组", None, "trim"),
     (P("3-45_DCDC", "3-45_DCDC_照片.png"), "XL4015 降压模块", None, "trim")],
    [(P("3-47_继电器", "3-47_继电器_照片.jpg"), "功率继电器", None, "trim"),
     (P("3-49_制动", "3-49_制动.png"), "失电弹簧制动器", (0, 0, 760, 405), None)],
], 1180, 900, "图3-21_电源与安全输出.png")
