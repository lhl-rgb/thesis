r"""
图 2.5  零记忆非线性变换法原理框图（经典标准符号）
  w(n) → [ 线性滤波器 H(f) ] → x(n) → [ 非线性变换 ] → z(n)
输出：figures/ch02/fig2_5.png (14.0 cm 宽, 300 DPI, 2x 超采样抗锯齿)
"""

import sys
from pathlib import Path
from PIL import ImageDraw

COMMON_DIR = Path(__file__).resolve().parent.parent / "common"
sys.path.insert(0, str(COMMON_DIR))
import xdu_plot_style as xdu


def rich_width(draw: ImageDraw.ImageDraw, text: str, pt: float) -> float:
    return sum(draw.textlength(seg, font=fnt) for seg, fnt, _ in xdu.parse_rich(text, pt))


def draw_rect_box(draw: ImageDraw.ImageDraw, cx: float, cy: float, w: float, h: float,
                  lines: list[str], pt: float = 10.0):
    max_w = max(rich_width(draw, ln, pt) for ln in lines)
    assert max_w <= w - 40, f"Box overflow: {lines} width={max_w:.1f} > w-40={w-40}"
    x1, y1, x2, y2 = cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2
    draw.rectangle([x1, y1, x2, y2], fill="#FFFFFF", outline=xdu.PALETTE["black"], width=4)
    xdu.draw_rich_multiline(draw, cx, cy, lines, pt=pt, fill=xdu.PALETTE["black"], line_gap=1.35)
    return x1, y1, x2, y2


def main():
    width_cm = 14.0
    height_cm = 2.4
    img, draw, W, H = xdu.new_canvas(height_cm=height_cm, width_cm=width_cm)

    cy = H / 2.0 + 14
    bh = 250

    b1 = draw_rect_box(draw, 1140, cy, 560, bh, ["线性滤波器", "[i]H[/i]([i]f[/i])"], pt=10.0)
    b2 = draw_rect_box(draw, 2170, cy, 560, bh, ["非线性变换"], pt=10.0)

    # 输入 w(n)
    in_x = 340
    xdu.draw_arrow(draw, in_x, cy, b1[0] - 6, cy, fill=xdu.PALETTE["black"], width=4)
    xdu.draw_rich(draw, (in_x + b1[0]) / 2, cy - 58, "[i]w[/i]([i]n[/i])", pt=10.2)

    # 中间 x(n)
    xdu.draw_arrow(draw, b1[2] + 4, cy, b2[0] - 6, cy, fill=xdu.PALETTE["black"], width=4)
    xdu.draw_rich(draw, (b1[2] + b2[0]) / 2, cy - 58, "[i]x[/i]([i]n[/i])", pt=10.2)

    # 输出 z(n)
    out_x = W - 340
    xdu.draw_arrow(draw, b2[2] + 4, cy, out_x, cy, fill=xdu.PALETTE["black"], width=4)
    xdu.draw_rich(draw, (b2[2] + out_x) / 2, cy - 58, "[i]z[/i]([i]n[/i])", pt=10.2)

    out_path = Path(__file__).resolve().parent / "fig2_5.png"
    xdu.save_figure(img, out_path, width_cm=width_cm)
    print("Saved classic standard fig2_5.png")


if __name__ == "__main__":
    main()
