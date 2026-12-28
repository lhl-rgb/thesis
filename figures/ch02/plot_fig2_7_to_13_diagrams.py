r"""
批量绘制 2.5.4 节四种相干相关海杂波生成原理框图（参照黄杰经典信号流框图风格，300 DPI）：
  - fig2_7.png  ：图2.7  相干相关瑞利杂波生成原理框图（参照黄杰图3-6）
  - fig2_9.png  ：图2.9  相干相关对数正态杂波生成原理框图（参照黄杰图3-17，对应式 2-30）
  - fig2_11.png ：图2.11 相干相关韦布尔杂波生成原理框图（参照黄杰图3-29，对应式 2-31）
  - fig2_13.png ：图2.13 相干相关K分布杂波生成原理框图（参照黄杰图3-41，对应式 2-32）
"""

import math
import sys
from pathlib import Path
from PIL import ImageDraw

COMMON_DIR = Path(__file__).resolve().parent.parent / "common"
sys.path.insert(0, str(COMMON_DIR))
import xdu_plot_style as xdu

BLK = xdu.PALETTE["black"]


def draw_rect_box(draw: ImageDraw.ImageDraw, cx: float, cy: float, w: float, h: float,
                  lines: list[str] | None = None, pt: float = 10.0, width: int = 4):
    x1, y1, x2, y2 = cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2
    draw.rectangle([x1, y1, x2, y2], fill="#FFFFFF", outline=BLK, width=width)
    if lines:
        xdu.draw_rich_multiline(draw, cx, cy, lines, pt=pt, fill=BLK, line_gap=1.32)
    return x1, y1, x2, y2


def draw_circle_op(draw: ImageDraw.ImageDraw, cx: float, cy: float, r: float, kind: str = "mul", width: int = 4):
    """绘制乘法器 (mul: X) 或加法器 (add: +)。"""
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill="#FFFFFF", outline=BLK, width=width)
    if kind == "mul":
        d = r * 0.707
        draw.line([(cx - d, cy - d), (cx + d, cy + d)], fill=BLK, width=width)
        draw.line([(cx - d, cy + d), (cx + d, cy - d)], fill=BLK, width=width)
    else:
        draw.line([(cx - r, cy), (cx + r, cy)], fill=BLK, width=width)
        draw.line([(cx, cy - r), (cx, cy + r)], fill=BLK, width=width)


def draw_junction_dot(draw: ImageDraw.ImageDraw, cx: float, cy: float, r: float = 10):
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=BLK, outline=BLK)


def draw_dashed_rect(draw: ImageDraw.ImageDraw, x1: float, y1: float, x2: float, y2: float,
                     dash: int = 18, gap: int = 12, width: int = 3):
    for (ax, ay, bx, by) in [(x1, y1, x2, y1), (x2, y1, x2, y2), (x2, y2, x1, y2), (x1, y2, x1, y1)]:
        dist = math.hypot(bx - ax, by - ay)
        ux, uy = (bx - ax) / dist, (by - ay) / dist
        pos = 0.0
        while pos < dist:
            seg_end = min(pos + dash, dist)
            draw.line([(ax + ux * pos, ay + uy * pos), (ax + ux * seg_end, ay + uy * seg_end)],
                      fill=BLK, width=width)
            pos += dash + gap


def draw_frac(draw: ImageDraw.ImageDraw, cx: float, cy: float, num: str, den: str,
              pt: float = 8.0, bar_pad: int = 10, bar_w: int = 3):
    """在 (cx, cy) 处绘制标准上下分式。"""
    w_num = sum(draw.textlength(s, font=f) for s, f, _ in xdu.parse_rich(num, pt))
    w_den = sum(draw.textlength(s, font=f) for s, f, _ in xdu.parse_rich(den, pt))
    half = max(w_num, w_den) / 2.0 + bar_pad
    draw.line([(cx - half, cy), (cx + half, cy)], fill=BLK, width=bar_w)
    h_off = pt * 300 / 72 * 0.78
    xdu.draw_rich(draw, cx, cy - h_off, num, pt=pt, fill=BLK, anchor="mm")
    xdu.draw_rich(draw, cx, cy + h_off + 2, den, pt=pt, fill=BLK, anchor="mm")
    return half * 2


def plot_fig2_7_rayleigh(out_dir: Path):
    """图 2.7  相干相关瑞利杂波生成原理框图（参照黄杰图3-6）"""
    width_cm, height_cm = 14.0, 2.5
    img, draw, W, H = xdu.new_canvas(height_cm=height_cm, width_cm=width_cm)
    cy = H / 2.0 + 8
    dy = 88

    b = draw_rect_box(draw, W / 2.0, cy, 460, 320, ["[i]H[/i]([i]f[/i])"], pt=11.0)

    in_x1 = 920
    out_x2 = W - 920
    for sign, in_lbl, out_lbl in [
        (-1, "[i]w[/i][sub]I[/sub]([i]n[/i])", "[i]x[/i][sub]I[/sub]([i]n[/i])"),
        (+1, "[i]w[/i][sub]Q[/sub]([i]n[/i])", "[i]x[/i][sub]Q[/sub]([i]n[/i])"),
    ]:
        y = cy + sign * dy
        xdu.draw_arrow(draw, in_x1, y, b[0] - 6, y, fill=BLK, width=4)
        xdu.draw_rich(draw, (in_x1 + b[0]) / 2, y - 48, in_lbl, pt=10.5)
        xdu.draw_arrow(draw, b[2] + 4, y, out_x2, y, fill=BLK, width=4)
        xdu.draw_rich(draw, (b[2] + out_x2) / 2, y - 48, out_lbl, pt=10.5)

    xdu.save_figure(img, out_dir / "fig2_7.png", width_cm=width_cm)


def plot_fig2_9_lognormal(out_dir: Path):
    """图 2.9  相干相关对数正态杂波生成原理框图（参照黄杰图3-17，对应式 2-30）"""
    width_cm, height_cm = 14.0, 4.9
    img, draw, W, H = xdu.new_canvas(height_cm=height_cm, width_cm=width_cm)

    # 上主路坐标
    y_top = 210
    y_bot = 365
    y_mid = (y_top + y_bot) / 2.0
    # 下幅值支路坐标
    y_amp = 760

    # 1) 线性滤波器 H(f)
    b_hf = draw_rect_box(draw, 540, y_mid, 300, 320, ["[i]H[/i]([i]f[/i])"], pt=10.8)

    # 输入白噪声 w_I(n), w_Q(n)
    x_in = 140
    for y, lbl in [(y_top, "[i]w[/i][sub]I[/sub]([i]n[/i])"), (y_bot, "[i]w[/i][sub]Q[/sub]([i]n[/i])")]:
        xdu.draw_arrow(draw, x_in, y, b_hf[0] - 6, y, fill=BLK, width=4)
        xdu.draw_rich(draw, (x_in + b_hf[0]) / 2, y - 46, lbl, pt=10.0)

    # 2) 相位单位化框（参照黄杰图3-17：exp[j tan^-1(x_Q / x_I)]）
    b_ph = draw_rect_box(
        draw, 1620, y_mid, 840, 320,
        ["exp{ j tan[sup]−1[/sup]([i]x[/i][sub]Q[/sub] / [i]x[/i][sub]I[/sub]) }"],
        pt=10.4,
    )

    # H(f) -> 相位框连线，并在中间取节点分支至下支路
    x_tap_i = 870
    x_tap_q = 970
    xdu.draw_arrow(draw, b_hf[2] + 4, y_top, b_ph[0] - 6, y_top, fill=BLK, width=4)
    xdu.draw_arrow(draw, b_hf[2] + 4, y_bot, b_ph[0] - 6, y_bot, fill=BLK, width=4)
    xdu.draw_rich(draw, 1085, y_top - 48, "[i]x[/i][sub]I[/sub]([i]n[/i])", pt=10.0)
    xdu.draw_rich(draw, 1085, y_bot - 48, "[i]x[/i][sub]Q[/sub]([i]n[/i])", pt=10.0)

    # 3) 下支路：|x|^2 平方和 + 正态分位映射 -> 乘 σ_ln -> 加 μ_ln -> exp(·) -> r_LN(n)
    # 平方和与高斯分位变换框（对应式 2-30）
    b_cdf = draw_rect_box(
        draw, 1180, y_amp, 660, 210,
        ["√2 erf[sup]−1[/sup](1 − 2e[sup]−([i]x[/i][sub]I[/sub][sup]2[/sup]+[i]x[/i][sub]Q[/sub][sup]2[/sup])[/sup])"],
        pt=9.4,
    )
    # 从 x_I, x_Q 向下引出进入下支路框
    draw_junction_dot(draw, x_tap_i, y_top)
    draw_junction_dot(draw, x_tap_q, y_bot)
    # 从 x_tap_i 向下经左侧进入 b_cdf 左边上口，x_tap_q 进入 b_cdf 左边下口
    y_cdf_1 = y_amp - 42
    y_cdf_2 = y_amp + 42
    draw.line([(x_tap_i, y_top), (x_tap_i, y_cdf_1)], fill=BLK, width=4)
    xdu.draw_arrow(draw, x_tap_i, y_cdf_1, b_cdf[0] - 6, y_cdf_1, fill=BLK, width=4)
    # 注意 x_tap_i 穿过 y_bot（仅交叉不连接），x_tap_q 从 y_bot 向下再向左/右进入
    # 为避免与 b_cdf 左边重迭，将 b_cdf 右移到 x=1320，使 x_tap_i/q 均在 b_cdf 左侧！
    # 重算下支路水平布局，完全无交叉干扰：
    img, draw, W, H = xdu.new_canvas(height_cm=height_cm, width_cm=width_cm)
    b_hf = draw_rect_box(draw, 460, y_mid, 280, 310, ["[i]H[/i]([i]f[/i])"], pt=10.8)
    for y, lbl in [(y_top, "[i]w[/i][sub]I[/sub]([i]n[/i])"), (y_bot, "[i]w[/i][sub]Q[/sub]([i]n[/i])")]:
        xdu.draw_arrow(draw, 100, y, b_hf[0] - 6, y, fill=BLK, width=4)
        xdu.draw_rich(draw, 210, y - 46, lbl, pt=10.0)

    b_ph = draw_rect_box(
        draw, 1650, y_mid, 860, 310,
        ["exp[ j tan[sup]−1[/sup]([i]x[/i][sub]Q[/sub] / [i]x[/i][sub]I[/sub]) ]"],
        pt=10.4,
    )
    xdu.draw_arrow(draw, b_hf[2] + 4, y_top, b_ph[0] - 6, y_top, fill=BLK, width=4)
    xdu.draw_arrow(draw, b_hf[2] + 4, y_bot, b_ph[0] - 6, y_bot, fill=BLK, width=4)
    xdu.draw_rich(draw, 1040, y_top - 48, "[i]x[/i][sub]I[/sub]([i]n[/i])", pt=10.0)
    xdu.draw_rich(draw, 1040, y_bot - 48, "[i]x[/i][sub]Q[/sub]([i]n[/i])", pt=10.0)

    # 下支路严格在 x=720(tap_i), 805(tap_q) 右侧展开，保证框内文字留足余量
    x_ti, x_tq = 720, 805
    draw_junction_dot(draw, x_ti, y_top)
    draw_junction_dot(draw, x_tq, y_bot)

    b_cdf = draw_rect_box(
        draw, 1300, y_amp, 780, 210,
        ["√2 erf[sup]−1[/sup][1 − 2exp(−|[i]x[/i]|[sup]2[/sup])]"],
        pt=8.4,
    )
    y_c1, y_c2 = y_amp - 42, y_amp + 42
    draw.line([(x_ti, y_top), (x_ti, y_c1)], fill=BLK, width=4)
    xdu.draw_arrow(draw, x_ti, y_c1, b_cdf[0] - 6, y_c1, fill=BLK, width=4)
    draw.line([(x_tq, y_bot), (x_tq, y_c2)], fill=BLK, width=4)
    xdu.draw_arrow(draw, x_tq, y_c2, b_cdf[0] - 6, y_c2, fill=BLK, width=4)

    # 乘 σ_ln 与加 μ_ln（与黄杰图3-17 完全同构）
    r_op = 58
    x_mul_s = 1845
    x_add_m = 2070
    draw_circle_op(draw, x_mul_s, y_amp, r_op, "mul")
    draw_circle_op(draw, x_add_m, y_amp, r_op, "add")

    xdu.draw_arrow(draw, b_cdf[2] + 4, y_amp, x_mul_s - r_op - 6, y_amp, fill=BLK, width=4)
    xdu.draw_arrow(draw, x_mul_s + r_op + 4, y_amp, x_add_m - r_op - 6, y_amp, fill=BLK, width=4)

    # 下方输入 σ_ln 和 μ_ln
    y_param_bot = 1020
    xdu.draw_arrow(draw, x_mul_s, y_param_bot, x_mul_s, y_amp + r_op + 6, fill=BLK, width=4)
    xdu.draw_rich(draw, x_mul_s, y_param_bot + 44, "[i]σ[/i][sub]ln[/sub]", pt=10.2)

    xdu.draw_arrow(draw, x_add_m, y_param_bot, x_add_m, y_amp + r_op + 6, fill=BLK, width=4)
    xdu.draw_rich(draw, x_add_m, y_param_bot + 44, "[i]μ[/i][sub]ln[/sub]", pt=10.2)

    # exp(·) 框
    b_exp = draw_rect_box(draw, 2375, y_amp, 270, 170, ["exp(·)"], pt=10.2)
    xdu.draw_arrow(draw, x_add_m + r_op + 4, y_amp, b_exp[0] - 6, y_amp, fill=BLK, width=4)

    # 右侧两个错位乘法器（完全照黄杰图3-17的阶梯错位布局！）
    x_m1 = 2745
    x_m2 = 2925
    draw_circle_op(draw, x_m1, y_top, r_op, "mul")
    draw_circle_op(draw, x_m2, y_bot, r_op, "mul")

    # 相位框输出到两个乘法器
    xdu.draw_arrow(draw, b_ph[2] + 4, y_top, x_m1 - r_op - 6, y_top, fill=BLK, width=4)
    xdu.draw_arrow(draw, b_ph[2] + 4, y_bot, x_m2 - r_op - 6, y_bot, fill=BLK, width=4)
    xdu.draw_rich(draw, (b_ph[2] + x_m1 - r_op) / 2, y_top - 46, "cos[i]θ[/i]", pt=9.8)
    xdu.draw_rich(draw, (b_ph[2] + x_m2 - r_op) / 2 - 40, y_bot - 46, "sin[i]θ[/i]", pt=9.8)

    # exp(·) 输出 r_LN(n) 向上分别进入两个乘法器
    draw.line([(b_exp[2] + 4, y_amp), (x_m2, y_amp)], fill=BLK, width=4)
    xdu.draw_rich(draw, (b_exp[2] + x_m1) / 2 - 6, y_amp - 48, "[i]r[/i][sub]LN[/sub]([i]n[/i])", pt=9.4)
    draw_junction_dot(draw, x_m1, y_amp)
    xdu.draw_arrow(draw, x_m1, y_amp, x_m1, y_top + r_op + 6, fill=BLK, width=4)
    xdu.draw_arrow(draw, x_m2, y_amp, x_m2, y_bot + r_op + 6, fill=BLK, width=4)

    # 最终输出 u_LN(n) 与 v_LN(n)
    x_out = 3250
    xdu.draw_arrow(draw, x_m1 + r_op + 4, y_top, x_out, y_top, fill=BLK, width=4)
    xdu.draw_arrow(draw, x_m2 + r_op + 4, y_bot, x_out, y_bot, fill=BLK, width=4)
    xdu.draw_rich(draw, 3095, y_top - 48, "[i]u[/i][sub]LN[/sub]([i]n[/i])", pt=10.0)
    xdu.draw_rich(draw, 3110, y_bot - 48, "[i]v[/i][sub]LN[/sub]([i]n[/i])", pt=10.0)

    xdu.save_figure(img, out_dir / "fig2_9.png", width_cm=width_cm)


def plot_fig2_11_weibull(out_dir: Path):
    """图 2.11  相干相关韦布尔杂波生成原理框图（参照黄杰图3-29，对应式 2-31）"""
    width_cm, height_cm = 14.0, 4.9
    img, draw, W, H = xdu.new_canvas(height_cm=height_cm, width_cm=width_cm)

    cy = 640
    y_top_main = 415
    y_bot_main = 865
    y_sq_top = 505
    y_sq_bot = 775

    # 1) 虚线框 "非线性变换"（完全参照黄杰图3-29）
    dx1, dy1, dx2, dy2 = 910, 215, 2900, 1065
    draw_dashed_rect(draw, dx1, dy1, dx2, dy2, dash=18, gap=12, width=3)
    xdu.draw_rich(draw, (dx1 + dx2) / 2.0, dy1 - 62, "非线性变换", pt=10.4)

    # 2) 线性滤波器 H(f)
    b_hf = draw_rect_box(draw, 540, cy, 260, 560, ["[i]H[/i]([i]f[/i])"], pt=10.8)

    # 输入 w_I(n), w_Q(n)
    x_in = 120
    for y, lbl in [(y_top_main, "[i]w[/i][sub]I[/sub]([i]n[/i])"), (y_bot_main, "[i]w[/i][sub]Q[/sub]([i]n[/i])")]:
        xdu.draw_arrow(draw, x_in, y, b_hf[0] - 6, y, fill=BLK, width=4)
        xdu.draw_rich(draw, (x_in + b_hf[0]) / 2, y - 48, lbl, pt=10.0)

    # 3) 中间元件：两个 (·)^2 方框、一个加法器 ⊕、幂变换框、两个乘法器 ⊗
    b_sq1 = draw_rect_box(draw, 1265, y_sq_top, 230, 145, ["(·)[sup]2[/sup]"], pt=10.4)
    b_sq2 = draw_rect_box(draw, 1265, y_sq_bot, 230, 145, ["(·)[sup]2[/sup]"], pt=10.4)

    r_op = 64
    x_add = 1605
    draw_circle_op(draw, x_add, cy, r_op, "add")

    # 幂变换框：b_w (·)^(1/k_w - 1/2)（手绘真分式上标，彻底杜绝字符拥挤）
    b_pow = draw_rect_box(draw, 2105, cy, 560, 245, lines=None)
    # 在 b_pow 内部居中绘制 b_w (·) 及右上角 (1/k_w - 1/2)
    xdu.draw_rich(draw, 1945, cy + 26, "[i]b[/i][sub]w[/sub](·)", pt=11.0, anchor="mm")
    xdu.draw_rich(draw, 2055, cy - 38, "(", pt=13.5, anchor="mm")
    draw_frac(draw, 2122, cy - 36, "1", "[i]k[/i][sub]w[/sub]", pt=7.6, bar_pad=8, bar_w=3)
    xdu.draw_rich(draw, 2195, cy - 36, "−", pt=9.5, anchor="mm")
    draw_frac(draw, 2262, cy - 36, "1", "2", pt=7.6, bar_pad=8, bar_w=3)
    xdu.draw_rich(draw, 2322, cy - 38, ")", pt=13.5, anchor="mm")

    # 输出侧两个乘法器 ⊗
    x_mul = 2700
    draw_circle_op(draw, x_mul, y_top_main, r_op, "mul")
    draw_circle_op(draw, x_mul, y_bot_main, r_op, "mul")

    # 4) 连线（精确还原黄杰图3-29拓扑）
    # H(f) 输出 x_I(n), x_Q(n) -> 经上方/下方绕过虚线内部直达两个 ⊗
    x_split = 1020
    # 上线：H(f) -> x_split -> 向上绕至 y=310 -> 水平至 x_mul -> 向下进上 ⊗
    y_bypass_top = 295
    y_bypass_bot = 985

    draw.line([(b_hf[2] + 4, y_top_main), (x_split, y_top_main)], fill=BLK, width=4)
    xdu.draw_rich(draw, (b_hf[2] + dx1) / 2, y_top_main - 48, "[i]x[/i][sub]I[/sub]([i]n[/i])", pt=10.0)
    draw_junction_dot(draw, x_split, y_top_main)
    # 上支到上乘法器
    draw.line([(x_split, y_top_main), (x_split, y_bypass_top), (x_mul, y_bypass_top)], fill=BLK, width=4)
    xdu.draw_arrow(draw, x_mul, y_bypass_top, x_mul, y_top_main - r_op - 6, fill=BLK, width=4)
    # 下支到上 (·)^2
    draw.line([(x_split, y_top_main), (x_split, y_sq_top)], fill=BLK, width=4)
    xdu.draw_arrow(draw, x_split, y_sq_top, b_sq1[0] - 6, y_sq_top, fill=BLK, width=4)

    # 下线：H(f) -> x_split -> 向下绕至 y=985 -> 水平至 x_mul -> 向上进下 ⊗
    draw.line([(b_hf[2] + 4, y_bot_main), (x_split, y_bot_main)], fill=BLK, width=4)
    xdu.draw_rich(draw, (b_hf[2] + dx1) / 2, y_bot_main - 48, "[i]x[/i][sub]Q[/sub]([i]n[/i])", pt=10.0)
    draw_junction_dot(draw, x_split, y_bot_main)
    draw.line([(x_split, y_bot_main), (x_split, y_bypass_bot), (x_mul, y_bypass_bot)], fill=BLK, width=4)
    xdu.draw_arrow(draw, x_mul, y_bypass_bot, x_mul, y_bot_main + r_op + 6, fill=BLK, width=4)
    draw.line([(x_split, y_bot_main), (x_split, y_sq_bot)], fill=BLK, width=4)
    xdu.draw_arrow(draw, x_split, y_sq_bot, b_sq2[0] - 6, y_sq_bot, fill=BLK, width=4)

    # 两个 (·)^2 -> 加法器 ⊕
    draw.line([(b_sq1[2] + 4, y_sq_top), (x_add, y_sq_top)], fill=BLK, width=4)
    xdu.draw_arrow(draw, x_add, y_sq_top, x_add, cy - r_op - 6, fill=BLK, width=4)
    draw.line([(b_sq2[2] + 4, y_sq_bot), (x_add, y_sq_bot)], fill=BLK, width=4)
    xdu.draw_arrow(draw, x_add, y_sq_bot, x_add, cy + r_op + 6, fill=BLK, width=4)

    # 加法器 ⊕ -> 幂变换框
    xdu.draw_arrow(draw, x_add + r_op + 4, cy, b_pow[0] - 6, cy, fill=BLK, width=4)

    # 幂变换框 -> 分支进入上/下乘法器左侧
    x_fan = 2515
    draw.line([(b_pow[2] + 4, cy), (x_fan, cy)], fill=BLK, width=4)
    draw_junction_dot(draw, x_fan, cy)
    draw.line([(x_fan, y_top_main), (x_fan, y_bot_main)], fill=BLK, width=4)
    xdu.draw_arrow(draw, x_fan, y_top_main, x_mul - r_op - 6, y_top_main, fill=BLK, width=4)
    xdu.draw_arrow(draw, x_fan, y_bot_main, x_mul - r_op - 6, y_bot_main, fill=BLK, width=4)

    # 最终输出 u_W(n), v_W(n)
    x_out = 3210
    xdu.draw_arrow(draw, x_mul + r_op + 4, y_top_main, x_out, y_top_main, fill=BLK, width=4)
    xdu.draw_arrow(draw, x_mul + r_op + 4, y_bot_main, x_out, y_bot_main, fill=BLK, width=4)
    xdu.draw_rich(draw, (dx2 + x_out) / 2, y_top_main - 48, "[i]u[/i][sub]W[/sub]([i]n[/i])", pt=10.0)
    xdu.draw_rich(draw, (dx2 + x_out) / 2, y_bot_main - 48, "[i]v[/i][sub]W[/sub]([i]n[/i])", pt=10.0)

    xdu.save_figure(img, out_dir / "fig2_11.png", width_cm=width_cm)


def plot_fig2_13_k(out_dir: Path):
    """图 2.13  相干相关K分布杂波生成原理框图（参照黄杰图3-41，细化式 2-32 纹理变换链）"""
    width_cm, height_cm = 14.0, 4.1
    img, draw, W, H = xdu.new_canvas(height_cm=height_cm, width_cm=width_cm)

    cy_top = 240
    cy_bot = 700
    bh = 195

    # 上支路 FIR 滤波器 H_1(f) 与下支路窄带低通 H_2(f)
    b_h1 = draw_rect_box(draw, 760, cy_top, 380, bh, ["[i]H[/i][sub]1[/sub]([i]f[/i])"], pt=10.6)
    b_h2 = draw_rect_box(draw, 760, cy_bot, 380, bh, ["[i]H[/i][sub]2[/sub]([i]f[/i])"], pt=10.6)

    # 虚线框 "非线性变换" 包裹下支路三步显式变换：Φ(·) -> F_Γ^-1(·; ν, θ) -> √(·)
    dx1, dy1, dx2, dy2 = 1230, 515, 2555, 885
    draw_dashed_rect(draw, dx1, dy1, dx2, dy2, dash=18, gap=12, width=3)
    xdu.draw_rich(draw, (dx1 + dx2) / 2.0, dy1 - 54, "非线性变换", pt=9.8)

    b_phi = draw_rect_box(draw, 1445, cy_bot, 290, 175, ["[i]Φ[/i](·)"], pt=10.2)
    b_gam = draw_rect_box(draw, 1915, cy_bot, 430, 175, ["[i]F[/i][sub]Γ[/sub][sup]−1[/sup](·; [i]ν[/i], [i]θ[/i])"], pt=10.0)
    b_sqr = draw_rect_box(draw, 2360, cy_bot, 240, 175, ["√(·)"], pt=10.4)

    # 乘法器 ⊗
    mul_cx, mul_cy, mul_r = 2810, cy_top, 60
    draw_circle_op(draw, mul_cx, mul_cy, mul_r, "mul")

    # 输入 w_1(n), w_2(n)
    x_in = 160
    xdu.draw_arrow(draw, x_in, cy_top, b_h1[0] - 6, cy_top, fill=BLK, width=4)
    xdu.draw_rich(draw, (x_in + b_h1[0]) / 2, cy_top - 48, "[i]w[/i][sub]1[/sub]([i]n[/i])", pt=10.2)
    xdu.draw_arrow(draw, x_in, cy_bot, b_h2[0] - 6, cy_bot, fill=BLK, width=4)
    xdu.draw_rich(draw, (x_in + b_h2[0]) / 2, cy_bot - 48, "[i]w[/i][sub]2[/sub]([i]n[/i])", pt=10.2)

    # 上支路连线 y(n)
    xdu.draw_arrow(draw, b_h1[2] + 4, cy_top, mul_cx - mul_r - 6, cy_top, fill=BLK, width=4)
    xdu.draw_rich(draw, 1340, cy_top - 48, "[i]y[/i]([i]n[/i])", pt=10.2)

    # 下支路连线 z(n) -> Φ -> F_Γ^-1 -> τ(n) -> √(·) -> √τ(n) -> ⊗
    xdu.draw_arrow(draw, b_h2[2] + 4, cy_bot, b_phi[0] - 6, cy_bot, fill=BLK, width=4)
    xdu.draw_rich(draw, (b_h2[2] + dx1) / 2, cy_bot - 48, "[i]z[/i]([i]n[/i])", pt=10.2)

    xdu.draw_arrow(draw, b_phi[2] + 4, cy_bot, b_gam[0] - 6, cy_bot, fill=BLK, width=4)
    xdu.draw_arrow(draw, b_gam[2] + 4, cy_bot, b_sqr[0] - 6, cy_bot, fill=BLK, width=4)
    xdu.draw_rich(draw, (b_gam[2] + b_sqr[0]) / 2, cy_bot - 46, "[i]τ[/i]", pt=9.6)

    draw.line([(b_sqr[2] + 4, cy_bot), (mul_cx, cy_bot)], fill=BLK, width=4)
    xdu.draw_arrow(draw, mul_cx, cy_bot, mul_cx, mul_cy + mul_r + 6, fill=BLK, width=4)
    xdu.draw_rich(draw, (dx2 + mul_cx) / 2 + 12, cy_bot - 48, "√[i]τ[/i]([i]n[/i])", pt=9.8)

    # 输出 x_K(n)
    x_out = 3190
    xdu.draw_arrow(draw, mul_cx + mul_r + 4, cy_top, x_out, cy_top, fill=BLK, width=4)
    xdu.draw_rich(draw, (mul_cx + mul_r + x_out) / 2, cy_top - 48, "[i]x[/i][sub]K[/sub]([i]n[/i])", pt=10.2)

    xdu.save_figure(img, out_dir / "fig2_13.png", width_cm=width_cm)


def main():
    out_dir = Path(__file__).resolve().parent
    plot_fig2_7_rayleigh(out_dir)
    plot_fig2_9_lognormal(out_dir)
    plot_fig2_11_weibull(out_dir)
    plot_fig2_13_k(out_dir)
    print("Regenerated fig2_7, fig2_9, fig2_11, fig2_13 in detailed Huang Jie signal-flow style.")


if __name__ == "__main__":
    main()
