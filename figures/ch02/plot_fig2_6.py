r"""
图 2.6  球不变随机过程法原理框图（经典标准符号双支路结构）
  w_1(n) → [ H_1(f) ] ────────── y(n) ──────────→ ⊗ → x(n)
                                                  ↑
  w_2(n) → [ H_2(f) ] ── z(n) ──→ [ 非线性变换 ] ── s(n) ─┘
输出：figures/ch02/fig2_6.png (14.0 cm 宽, 300 DPI, 2x 超采样抗锯齿)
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
    height_cm = 3.8
    img, draw, W, H = xdu.new_canvas(height_cm=height_cm, width_cm=width_cm)

    cy_top = 240
    cy_bot = 665
    bh = 220

    b_h1 = draw_rect_box(draw, 1020, cy_top, 460, bh, ["[i]H[/i][sub]1[/sub]([i]f[/i])"], pt=10.2)
    b_h2 = draw_rect_box(draw, 1020, cy_bot, 460, bh, ["[i]H[/i][sub]2[/sub]([i]f[/i])"], pt=10.2)
    b_nl = draw_rect_box(draw, 1910, cy_bot, 520, bh, ["非线性变换"], pt=10.0)

    # 乘法器 ⊗
    mul_cx, mul_cy, mul_r = 2465, cy_top, 56
    draw.ellipse([mul_cx - mul_r, mul_cy - mul_r, mul_cx + mul_r, mul_cy + mul_r],
                 fill="#FFFFFF", outline=xdu.PALETTE["black"], width=4)
    d = mul_r * 0.68
    draw.line([(mul_cx - d, mul_cy - d), (mul_cx + d, mul_cy + d)], fill=xdu.PALETTE["black"], width=4)
    draw.line([(mul_cx - d, mul_cy + d), (mul_cx + d, mul_cy - d)], fill=xdu.PALETTE["black"], width=4)

    # 左侧输入 w_1(n) 和 w_2(n)
    in_x = 460
    xdu.draw_rich(draw, in_x - 125, cy_top, "[i]w[/i][sub]1[/sub]([i]n[/i])", pt=10.2, anchor="mm")
    xdu.draw_arrow(draw, in_x, cy_top, b_h1[0] - 6, cy_top, fill=xdu.PALETTE["black"], width=4)

    xdu.draw_rich(draw, in_x - 125, cy_bot, "[i]w[/i][sub]2[/sub]([i]n[/i])", pt=10.2, anchor="mm")
    xdu.draw_arrow(draw, in_x, cy_bot, b_h2[0] - 6, cy_bot, fill=xdu.PALETTE["black"], width=4)

    # 上支路：H_1(f) → ⊗（标注 y(n)）
    xdu.draw_arrow(draw, b_h1[2] + 4, cy_top, mul_cx - mul_r - 6, cy_top, fill=xdu.PALETTE["black"], width=4)
    xdu.draw_rich(draw, b_h1[2] + 200, cy_top - 56, "[i]y[/i]([i]n[/i])", pt=10.2)

    # 下支路：H_2(f) → 非线性变换（标注 z(n)）
    xdu.draw_arrow(draw, b_h2[2] + 4, cy_bot, b_nl[0] - 6, cy_bot, fill=xdu.PALETTE["black"], width=4)
    xdu.draw_rich(draw, (b_h2[2] + b_nl[0]) / 2, cy_bot - 56, "[i]z[/i]([i]n[/i])", pt=10.2)

    # 非线性变换 → ⊗（折线，标注 s(n)）
    draw.line([(b_nl[2] + 4, cy_bot), (mul_cx, cy_bot)], fill=xdu.PALETTE["black"], width=4)
    xdu.draw_arrow(draw, mul_cx, cy_bot, mul_cx, mul_cy + mul_r + 6, fill=xdu.PALETTE["black"], width=4)
    xdu.draw_rich(draw, (b_nl[2] + mul_cx) / 2, cy_bot - 56, "[i]s[/i]([i]n[/i])", pt=10.2)

    # 输出：⊗ → x(n)
    out_x = 2850
    xdu.draw_arrow(draw, mul_cx + mul_r + 4, cy_top, out_x, cy_top, fill=xdu.PALETTE["black"], width=4)
    xdu.draw_rich(draw, out_x + 115, cy_top, "[i]x[/i]([i]n[/i])", pt=10.2, anchor="mm")

    out_path = Path(__file__).resolve().parent / "fig2_6.png"
    xdu.save_figure(img, out_path, width_cm=width_cm)
    print("Saved classic standard fig2_6.png")


if __name__ == "__main__":
    main()
