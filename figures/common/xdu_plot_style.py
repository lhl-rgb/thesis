r"""
西电硕士学位论文 Python 规范绘图基础模块（300 DPI / 五号宋体 + Times New Roman）

说明：
- 严格遵循《西安电子科技大学研究生学位论文撰写要求（2015年修订版）》：
  * 图内中文字体：宋体（SimSun），英文字体/数字：Times New Roman，变量斜体；
  * 字号基准：五号（10.5 pt，密集框图/子图可微调至 8.5～9.5 pt）；
  * 默认插入 Word 宽度 14.0 cm，300 DPI（1654 px），内部采用 2x 超采样抗锯齿；
  * 曲线图默认四边封闭 0.5 pt 细框、刻度朝内、虚线浅网格、纵横坐标标注“量 符号 / 单位”。
- 仅依赖 numpy 与 Pillow（本机主 Python 环境已内置，无需额外装包）。
- 用法示例：
    import sys
    sys.path.insert(0, r"D:\ZZZ_XDU_LHL\00 论文\对海监视雷达回波模拟器的设计与实现\figures\common")
    import xdu_plot_style as xdu
"""

import math
import os
import re
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

SUPERSAMPLE = 2
WIDTH_CM_DEFAULT = 14.0
DPI = 300
W_FINAL = int(round(WIDTH_CM_DEFAULT / 2.54 * DPI))  # 1654 px at 14.0 cm, 300 DPI
PT2PX = (DPI / 72.0) * SUPERSAMPLE

FONT_CN_PATH = r"C:\Windows\Fonts\simsun.ttc"
FONT_EN_PATH = r"C:\Windows\Fonts\times.ttf"
FONT_IT_PATH = r"C:\Windows\Fonts\timesi.ttf"
FONT_BD_PATH = r"C:\Windows\Fonts\timesbd.ttf"

# 克制、适合彩色与黑白打印的学术配色
PALETTE = {
    "black": "#111111",
    "gray": "#555555",
    "grid": "#DFE5EC",
    "blue": "#1F4E79",
    "blue_light": "#DCEAF7",
    "blue_mid": "#4A6FA5",
    "red": "#B83A2D",
    "red_light": "#FBE9E7",
    "green": "#2E7D5B",
    "green_light": "#EEF7F2",
    "orange": "#B36B2C",
    "orange_light": "#FFF6EE",
    "panel_bg": "#FAFBFD",
    "panel_edge": "#B9C8D8",
}

_font_cache = {}


def get_font(kind: str, pt: float) -> ImageFont.FreeTypeFont:
    px = max(12, int(round(pt * PT2PX)))
    key = (kind, px)
    if key not in _font_cache:
        if kind == "cn":
            _font_cache[key] = ImageFont.truetype(FONT_CN_PATH, px, index=0)
        elif kind == "it":
            _font_cache[key] = ImageFont.truetype(FONT_IT_PATH, px)
        elif kind == "bd":
            _font_cache[key] = ImageFont.truetype(FONT_BD_PATH, px)
        else:
            _font_cache[key] = ImageFont.truetype(FONT_EN_PATH, px)
    return _font_cache[key]


def new_canvas(height_cm: float, width_cm: float = WIDTH_CM_DEFAULT):
    """创建 2x 超采样白色画布，返回 (img, draw, W_px, H_px)。"""
    w_px = int(round(width_cm / 2.54 * DPI)) * SUPERSAMPLE
    h_px = int(round(height_cm / 2.54 * DPI)) * SUPERSAMPLE
    img = Image.new("RGB", (w_px, h_px), "white")
    return img, ImageDraw.Draw(img), w_px, h_px


def save_figure(img: Image.Image, out_path: str | Path, width_cm: float = WIDTH_CM_DEFAULT):
    """抗锯齿缩放至 300 DPI 并保存 PNG。"""
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    w_final = int(round(width_cm / 2.54 * DPI))
    h_final = int(round(img.height * (w_final / img.width)))
    resized = img.resize((w_final, h_final), Image.Resampling.LANCZOS)
    resized.save(str(out_path), dpi=(DPI, DPI))
    print(f"[xdu_plot_style] Saved {out_path} ({w_final}x{h_final} px @ {DPI} DPI)")


def parse_rich(text: str, pt: float = 9.5):
    """解析富文本标记：[i]...[/i] 斜体变量，[sub]...[/sub] 下标，[sup]...[/sup] 上标。"""
    runs = []
    it = sub = sup = False
    for tok in re.split(r"(\[i\]|\[/i\]|\[sub\]|\[/sub\]|\[sup\]|\[/sup\])", text):
        if tok == "[i]": it = True; continue
        if tok == "[/i]": it = False; continue
        if tok == "[sub]": sub = True; continue
        if tok == "[/sub]": sub = False; continue
        if tok == "[sup]": sup = True; continue
        if tok == "[/sup]": sup = False; continue
        if not tok: continue
        for seg in re.findall(r"[\u3000-\u9FFF\uFF00-\uFFEF]+|[^\u3000-\u9FFF\uFF00-\uFFEF]+", tok):
            is_cn = ord(seg[0]) >= 0x3000
            kind = "cn" if is_cn else ("it" if it else "en")
            cur_pt = pt * (0.72 if (sub or sup) else 1.0)
            dy = int(round(pt * PT2PX * (0.28 if sub else (-0.28 if sup else 0.0))))
            runs.append((seg, get_font(kind, cur_pt), dy))
    return runs


def draw_rich(draw: ImageDraw.ImageDraw, x: float, y: float, text: str,
              pt: float = 9.5, fill: str = "#111111", anchor: str = "mm"):
    """绘制中英混排富文本。anchor: 'lm'/'mm'/'rm'/'lt'/'mt'/'rt'/'lb'/'mb'/'rb'。"""
    runs = parse_rich(text, pt)
    total_w = sum(draw.textlength(seg, font=fnt) for seg, fnt, _ in runs)
    base_h = pt * PT2PX
    cx = x - total_w / 2.0 if anchor[0] == "m" else (x - total_w if anchor[0] == "r" else x)
    cy = y - base_h * 0.52 if anchor[1] == "m" else (y - base_h if anchor[1] == "b" else y)
    for seg, fnt, dy in runs:
        draw.text((cx, cy + dy), seg, font=fnt, fill=fill)
        cx += draw.textlength(seg, font=fnt)


def draw_rich_multiline(draw: ImageDraw.ImageDraw, x: float, y: float, lines: list[str],
                        pt: float = 9.0, fill: str = "#111111", line_gap: float = 1.30, anchor_x: str = "m"):
    lh = pt * PT2PX * line_gap
    y0 = y - lh * (len(lines) - 1) / 2.0
    for idx, line in enumerate(lines):
        draw_rich(draw, x, y0 + idx * lh, line, pt=pt, fill=fill, anchor=anchor_x + "m")


def draw_box(draw: ImageDraw.ImageDraw, x1: float, y1: float, x2: float, y2: float,
             fill: str = "#F5F8FC", outline: str = "#1F4E79", width: int = 4, radius: int = 14):
    draw.rounded_rectangle([x1, y1, x2, y2], radius=radius, fill=fill, outline=outline, width=width)


def draw_arrow(draw: ImageDraw.ImageDraw, x1: float, y1: float, x2: float, y2: float,
               fill: str = "#111111", width: int = 4, head_len: int = 22, head_w: int = 12):
    draw.line([(x1, y1), (x2, y2)], fill=fill, width=width)
    ang = math.atan2(y2 - y1, x2 - x1)
    p1 = (x2, y2)
    p2 = (x2 - head_len * math.cos(ang) + head_w * math.sin(ang),
          y2 - head_len * math.sin(ang) - head_w * math.cos(ang))
    p3 = (x2 - head_len * math.cos(ang) - head_w * math.sin(ang),
          y2 - head_len * math.sin(ang) + head_w * math.cos(ang))
    draw.polygon([p1, p2, p3], fill=fill)


def draw_dashed_line(draw: ImageDraw.ImageDraw, x1: float, y1: float, x2: float, y2: float,
                     fill: str = "#555555", width: int = 3, dash: int = 16, gap: int = 12):
    dist = math.hypot(x2 - x1, y2 - y1)
    if dist < 1:
        return
    dx, dy = (x2 - x1) / dist, (y2 - y1) / dist
    pos = 0.0
    while pos < dist:
        e = min(pos + dash, dist)
        draw.line([(x1 + dx * pos, y1 + dy * pos), (x1 + dx * e, y1 + dy * e)], fill=fill, width=width)
        pos += dash + gap


def draw_axes_2d(img: Image.Image, draw: ImageDraw.ImageDraw, box: tuple[float, float, float, float],
                 xmin: float, xmax: float, ymin: float, ymax: float,
                 xticks: list[float], yticks: list[float],
                 xlabel: str, ylabel: str, tick_pt: float = 9.0, label_pt: float = 9.8,
                 y_label_offset: int = 250):
    """绘制符合西电规范的二维坐标轴（四边框、内刻度、浅网格、旋转纵轴标题），返回 (map_x, map_y)。"""
    ax_x1, ax_y1, ax_x2, ax_y2 = box

    def map_x(xv):
        return ax_x1 + (xv - xmin) / (xmax - xmin) * (ax_x2 - ax_x1)

    def map_y(yv):
        return ax_y2 - (yv - ymin) / (ymax - ymin) * (ax_y2 - ax_y1)

    for xv in xticks:
        px = map_x(xv)
        draw_dashed_line(draw, px, ax_y1, px, ax_y2, fill=PALETTE["grid"], width=2, dash=10, gap=10)
    for yv in yticks:
        py = map_y(yv)
        draw_dashed_line(draw, ax_x1, py, ax_x2, py, fill=PALETTE["grid"], width=2, dash=10, gap=10)

    draw.rectangle([ax_x1, ax_y1, ax_x2, ax_y2], outline=PALETTE["black"], width=4)

    for xv in xticks:
        px = map_x(xv)
        draw.line([(px, ax_y2), (px, ax_y2 - 14)], fill=PALETTE["black"], width=3)
        draw.line([(px, ax_y1), (px, ax_y1 + 14)], fill=PALETTE["black"], width=3)
        lbl = f"{xv:g}" if abs(xv) > 1e-12 else "0"
        draw_rich(draw, px, ax_y2 + 42, lbl.replace("-", "−"), pt=tick_pt)

    for yv in yticks:
        py = map_y(yv)
        draw.line([(ax_x1, py), (ax_x1 + 14, py)], fill=PALETTE["black"], width=3)
        draw.line([(ax_x2, py), (ax_x2 - 14, py)], fill=PALETTE["black"], width=3)
        lbl = f"{yv:g}" if abs(yv) > 1e-12 else "0"
        draw_rich(draw, ax_x1 - 22, py, lbl.replace("-", "−"), pt=tick_pt, anchor="rm")

    draw_rich(draw, (ax_x1 + ax_x2) / 2, ax_y2 + 112, xlabel, pt=label_pt)

    ytmp = Image.new("RGBA", (1000, 140), (255, 255, 255, 0))
    yd = ImageDraw.Draw(ytmp)
    draw_rich(yd, 500, 70, ylabel, pt=label_pt, fill=PALETTE["black"])
    yrot = ytmp.rotate(90, expand=True)
    img.paste(yrot, (int(ax_x1 - y_label_offset), int((ax_y1 + ax_y2) / 2 - yrot.height / 2)), yrot)

    return map_x, map_y
