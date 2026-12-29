r"""
第三章 3.3.3 节正式配图生成脚本（300 DPI，西电五号宋体 + Times New Roman）
输出：
- fig3_10.png：基于共享内存的方位叠加核函数融合与无体冲突布局示意
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "common"))
import xdu_plot_style as xdu

S = xdu.SUPERSAMPLE
INK = "#142F45"
BLUE = "#1F4E79"
BLUE_BG = "#E4EFFA"
GREEN = "#1F6E58"
GREEN_BG = "#E2F3EC"
ORANGE = "#A64B17"
ORANGE_BG = "#FDF0E4"
GRAY = "#5E7182"
GRAY_BG = "#F2F5F8"
PANEL_EDGE = "#5B748A"


def pt_xy(x, y):
    return (round(x * S), round(y * S))


def rect(draw, x, y, w, h, fill, outline=INK, width=2.0, radius=0):
    box = [pt_xy(x, y), pt_xy(x + w, y + h)]
    w_px = max(1, round(width * S))
    if radius > 0:
        draw.rounded_rectangle(box, radius=round(radius * S), fill=fill, outline=outline, width=w_px)
    else:
        draw.rectangle(box, fill=fill, outline=outline, width=w_px)


def text_width_u(draw, s, pt):
    runs = xdu.parse_rich(s, pt)
    return sum(draw.textlength(seg, font=fnt) for seg, fnt, _ in runs) / S


def draw_txt(draw, x, y, s, pt=8.0, color=INK, anchor="mm", max_w=None):
    if max_w is not None:
        w = text_width_u(draw, s, pt)
        assert w <= max_w, f"Text overflow: '{s}' width={w:.1f} > max_w={max_w:.1f} at pt={pt}"
    xdu.draw_rich(draw, x * S, y * S, s, pt=pt, fill=color, anchor=anchor)


def draw_lines(draw, x, y, lines, pt=7.5, color=INK, line_gap=1.28, max_w=None):
    if max_w is not None:
        for line in lines:
            w = text_width_u(draw, line, pt)
            assert w <= max_w, f"Line overflow: '{line}' width={w:.1f} > max_w={max_w:.1f} at pt={pt}"
    xdu.draw_rich_multiline(draw, x * S, y * S, lines, pt=pt, fill=color, line_gap=line_gap)


def arrow(draw, x1, y1, x2, y2, color=INK, width=2.1, head_len=14, head_w=7.5):
    xdu.draw_arrow(
        draw, x1 * S, y1 * S, x2 * S, y2 * S,
        fill=color, width=max(2, round(width * S)),
        head_len=head_len * S, head_w=head_w * S,
    )


def draw_dots(draw, cx, cy, color=INK):
    for dx in (-14, 0, 14):
        draw.ellipse([pt_xy(cx + dx - 3, cy - 3), pt_xy(cx + dx + 3, cy + 3)], fill=color)


def make_fig3_10():
    """图3.10：基于共享内存的方位叠加核函数融合与无体冲突布局示意"""
    H_PX = 1480
    img, draw, _, _ = xdu.new_canvas(H_PX * 2.54 / 300.0)

    # =========================================================================
    # 子图 (a)：分离双核函数（全局显存中转） vs 融合单核函数（片上共享内存）
    # =========================================================================
    p1_y, p1_h = 18, 488
    rect(draw, 18, p1_y, 1618, p1_h, "#FAFBFD", "#B6C6D6", width=1.8, radius=16)

    # 上行：分离双核函数
    y1 = 128
    bh = 104
    draw_lines(draw, 84, y1, ["分离", "双核"], pt=8.2, color=ORANGE, max_w=104)

    a1 = (150, y1 - bh / 2, 310, bh)
    a2 = (594, y1 - bh / 2, 344, bh)
    a3 = (1072, y1 - bh / 2, 266, bh)
    a4 = (1418, y1 - bh / 2, 188, bh)

    rect(draw, *a1, GREEN_BG, GREEN, width=1.9, radius=8)
    draw_lines(draw, a1[0] + a1[2] / 2, y1, ["核函数 1：散射计算", "计算各单元 [i]a[/i][sub][i]j,i[/i][/sub]([i]m[/i])"], pt=7.1, color=GREEN, max_w=a1[2] - 20)

    rect(draw, *a2, ORANGE_BG, ORANGE, width=1.9, radius=8)
    draw_lines(draw, a2[0] + a2[2] / 2, y1, ["全局显存中间矩阵", "[i]N[/i][sub]a[/sub] × [i]M[/i]（1 写 1 读）"], pt=7.2, color=ORANGE, max_w=a2[2] - 20)

    rect(draw, *a3, GREEN_BG, GREEN, width=1.9, radius=8)
    draw_lines(draw, a3[0] + a3[2] / 2, y1, ["核函数 2", "沿方位相干累加"], pt=7.5, color=GREEN, max_w=a3[2] - 20)

    rect(draw, *a4, BLUE_BG, BLUE, width=1.9, radius=8)
    draw_lines(draw, a4[0] + a4[2] / 2, y1, ["输出", "[i]c[/i][sub][i]i[/i][/sub]([i]m[/i])"], pt=7.6, color=BLUE, max_w=a4[2] - 18)

    arrow(draw, a1[0] + a1[2] + 4, y1, a2[0] - 4, y1, color=ORANGE, width=2.2)
    draw_txt(draw, (a1[0] + a1[2] + a2[0]) / 2, y1 - 24, "写显存", pt=7.1, color=ORANGE, max_w=126)
    arrow(draw, a2[0] + a2[2] + 4, y1, a3[0] - 4, y1, color=ORANGE, width=2.2)
    draw_txt(draw, (a2[0] + a2[2] + a3[0]) / 2, y1 - 24, "读显存", pt=7.1, color=ORANGE, max_w=126)
    arrow(draw, a3[0] + a3[2] + 4, y1, a4[0] - 4, y1, color=INK, width=2.2)

    xdu.draw_dashed_line(draw, 44 * S, 218 * S, 1608 * S, 218 * S, fill="#C5D2DF", width=2, dash=12, gap=9)

    # 下行：融合单核函数
    y2 = 348
    draw_lines(draw, 84, y2, ["融合", "单核"], pt=8.2, color=GREEN, max_w=104)

    fb_x, fb_y, fb_w, fb_h = 150, y2 - 80, 1188, 160
    rect(draw, fb_x, fb_y, fb_w, fb_h, "#F1FBF6", GREEN, width=2.0, radius=12)
    bw_top = 740
    rect(draw, fb_x + (fb_w - bw_top) / 2, fb_y - 22, bw_top, 42, "white", GREEN, width=1.6, radius=7)
    draw_txt(draw, fb_x + fb_w / 2, fb_y - 1, "融合核函数（片上交换，消除 2[i]N[/i][sub]a[/sub][i]M[/i][i]b[/i][sub]c[/sub] 中间流量）", pt=7.2, color=GREEN, max_w=bw_top - 20)

    f1 = (176, y2 - 42, 306, 98)
    f2 = (548, y2 - 42, 344, 98)
    f3 = (958, y2 - 42, 354, 98)
    f4 = (1418, y2 - 42, 188, 98)

    rect(draw, *f1, GREEN_BG, GREEN, width=1.9, radius=8)
    draw_lines(draw, f1[0] + f1[2] / 2, y2 + 7, ["二维线程块 ([i]D[/i][sub][i]x[/i][/sub], [i]N[/i][sub]a[/sub])", "并行求 [i]a[/i][sub][i]j,i[/i][/sub]([i]m[/i])"], pt=7.4, color=GREEN, max_w=f1[2] - 20)

    rect(draw, *f2, "#FFFFFF", GREEN, width=1.9, radius=8)
    draw_lines(draw, f2[0] + f2[2] / 2, y2 + 7, ["写入片上共享内存", "块内栅栏同步"], pt=7.4, color=INK, max_w=f2[2] - 20)

    rect(draw, *f3, GREEN_BG, GREEN, width=1.9, radius=8)
    draw_lines(draw, f3[0] + f3[2] / 2, y2 + 7, ["首行线程 ([i]t[/i][sub][i]y[/i][/sub] = 0)", "按序累加 [i]N[/i][sub]a[/sub] 方位"], pt=7.4, color=GREEN, max_w=f3[2] - 20)

    rect(draw, *f4, BLUE_BG, BLUE, width=1.9, radius=8)
    draw_lines(draw, f4[0] + f4[2] / 2, y2 + 7, ["输出", "[i]c[/i][sub][i]i[/i][/sub]([i]m[/i])"], pt=7.6, color=BLUE, max_w=f4[2] - 18)

    arrow(draw, f1[0] + f1[2] + 4, y2 + 7, f2[0] - 4, y2 + 7, color=GREEN, width=2.2)
    arrow(draw, f2[0] + f2[2] + 4, y2 + 7, f3[0] - 4, y2 + 7, color=GREEN, width=2.2)
    arrow(draw, fb_x + fb_w + 4, y2 + 7, f4[0] - 4, y2 + 7, color=INK, width=2.2)

    draw_txt(draw, 827, p1_y + p1_h - 26, "(a) 分离双核函数与融合单核函数的数据通路对比", pt=8.8, color=INK)

    # =========================================================================
    # 子图 (b)：单个线程块内 SoA 共享内存无体冲突存储与方位归约
    # =========================================================================
    p2_y, p2_h = 532, 930
    rect(draw, 18, p2_y, 1618, p2_h, "#FAFBFD", "#B6C6D6", width=1.8, radius=16)

    draw_txt(
        draw, 827, p2_y + 38,
        "单个线程块 [i]b[/i][sub][i]x[/i][/sub]（负责 [i]D[/i][sub][i]x[/i][/sub] 个连续散射距离格与全部 [i]N[/i][sub]a[/sub] 个活动方位）",
        pt=7.8, color=BLUE, max_w=1500,
    )

    # 左：实部共享内存数组 S_re[N_a][D_x]；右：虚部共享内存数组 S_im[N_a][D_x]
    def draw_smem_matrix(x_left, y_top, title, sym, col, bg):
        mw = 684
        mh = 330
        rect(draw, x_left, y_top, mw, mh, "#FFFFFF", col, width=1.9, radius=10)
        draw_txt(draw, x_left + mw / 2, y_top + 28, title, pt=7.4, color=col, max_w=mw - 20)

        col_ws = [118, 118, 118, 84, 128]
        col_hdrs = ["[i]t[/i][sub][i]x[/i][/sub]=0", "[i]t[/i][sub][i]x[/i][/sub]=1", "[i]t[/i][sub][i]x[/i][/sub]=2", None, "[i]t[/i][sub][i]x[/i][/sub]=[i]D[/i][sub][i]x[/i][/sub]−1"]
        bank_hdrs = ["体 0", "体 1", "体 2", None, "体 31"]
        gx0 = x_left + 104
        gy0 = y_top + 92
        rh = 58

        # 列标题与存储体编号
        cx = gx0
        for cw, chdr, bhdr in zip(col_ws, col_hdrs, bank_hdrs):
            if chdr:
                draw_txt(draw, cx + cw / 2, y_top + 64, chdr, pt=6.9, color=INK, max_w=cw - 4)
            if bhdr:
                draw_txt(draw, cx + cw / 2, y_top + mh - 24, bhdr, pt=6.8, color=GRAY, max_w=cw - 4)
            cx += cw

        row_lbls = ["[i]a[/i] = 0", "[i]a[/i] = 1", "[i]N[/i][sub]a[/sub]−1"]
        for r_idx, rlbl in enumerate(row_lbls):
            ry = gy0 + r_idx * (rh + 10)
            draw_txt(draw, x_left + 52, ry + rh / 2, rlbl, pt=7.0, color=col, max_w=96)
            cx = gx0
            for c_idx, cw in enumerate(col_ws):
                rect(draw, cx + 3, ry, cw - 6, rh, bg if c_idx != 3 else GRAY_BG, col if c_idx != 3 else "#9BAAB8", width=1.5, radius=5)
                if c_idx == 3:
                    draw_dots(draw, cx + cw / 2, ry + rh / 2, GRAY)
                else:
                    sub_t = str(c_idx) if c_idx < 3 else "[i]D[/i][sub][i]x[/i][/sub]−1"
                    sub_a = str(r_idx) if r_idx < 2 else "[i]N[/i][sub]a[/sub]−1"
                    if c_idx < 3 and r_idx < 2:
                        lbl = f"{sym}[{sub_a}][{sub_t}]"
                    else:
                        lbl = f"{sym}[·]"
                    draw_txt(draw, cx + cw / 2, ry + rh / 2, lbl, pt=6.8, color=col, max_w=cw - 10)
                cx += cw

        draw_txt(draw, x_left + 50, y_top + mh - 24, "Bank:", pt=6.8, color=GRAY, max_w=88)
        return (x_left + mw / 2, y_top + mh)

    c_re = draw_smem_matrix(74, p2_y + 76, "实部共享内存 [i]S[/i][sub]re[/sub][[i]N[/i][sub]a[/sub]][[i]D[/i][sub][i]x[/i][/sub]]（SoA，4 B 步长）", "[i]S[/i][sub]re[/sub]", BLUE, BLUE_BG)
    c_im = draw_smem_matrix(896, p2_y + 76, "虚部共享内存 [i]S[/i][sub]im[/sub][[i]N[/i][sub]a[/sub]][[i]D[/i][sub][i]x[/i][/sub]]（SoA，4 B 步长）", "[i]S[/i][sub]im[/sub]", GREEN, GREEN_BG)

    # 块内同步栅栏条
    sync_y = p2_y + 474
    rect(draw, 74, sync_y, 1506, 66, ORANGE_BG, ORANGE, width=2.0, radius=10)
    draw_txt(
        draw, 827, sync_y + 33,
        "块内栅栏同步（__syncthreads）：确保全部 [i]N[/i][sub]a[/sub] 个方位贡献写入片上共享内存完成",
        pt=7.6, color=ORANGE, max_w=1380,
    )
    arrow(draw, c_re[0], c_re[1] + 4, c_re[0], sync_y - 4, color=BLUE, width=2.2)
    arrow(draw, c_im[0], c_im[1] + 4, c_im[0], sync_y - 4, color=GREEN, width=2.2)

    # 归约框：首行线程 t_y = 0 按固定方位次序累加
    red_y = p2_y + 604
    rect(draw, 224, red_y, 1206, 112, "#FFFFFF", INK, width=2.0, radius=10)
    draw_lines(
        draw, 827, red_y + 56,
        [
            "仅首行线程（[i]t[/i][sub][i]y[/i][/sub] = 0，共 [i]D[/i][sub][i]x[/i][/sub] 个连续线程）沿方位序 [i]a[/i] = 0 至 [i]N[/i][sub]a[/sub]−1 顺序累加",
            "实部 Σ[i]S[/i][sub]re[/sub][[i]a[/i]][[i]t[/i][sub][i]x[/i][/sub]] 与虚部 Σ[i]S[/i][sub]im[/sub][[i]a[/i]][[i]t[/i][sub][i]x[/i][/sub]] 无存储体冲突读取，严格保留原始累加次序",
        ],
        pt=7.4, color=INK, line_gap=1.36, max_w=1170,
    )
    arrow(draw, 827, sync_y + 66 + 4, 827, red_y - 4, color=ORANGE, width=2.2)

    # 输出至全局显存 c_i(m)
    out_y = p2_y + 776
    rect(draw, 374, out_y, 906, 76, BLUE_BG, BLUE, width=2.0, radius=10)
    draw_txt(
        draw, 827, out_y + 38,
        "合并写回全局显存：连续 [i]D[/i][sub][i]x[/i][/sub] 个距离格复散射响应 [i]c[/i][sub][i]i[/i][/sub]([i]m[/i])",
        pt=7.4, color=BLUE, max_w=870,
    )
    arrow(draw, 827, red_y + 112 + 4, 827, out_y - 4, color=BLUE, width=2.2)

    draw_txt(draw, 827, p2_y + p2_h - 30, "(b) 线程块内 SoA 无存储体冲突共享内存布局与顺序归约机制", pt=8.8, color=INK)

    xdu.save_figure(img, HERE / "fig3_10.png")


if __name__ == "__main__":
    make_fig3_10()
