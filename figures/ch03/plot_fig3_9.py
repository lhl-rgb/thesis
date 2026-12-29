r"""
第三章 3.3.2 节正式配图生成脚本（300 DPI，西电五号宋体 + Times New Roman）
输出：
- fig3_9.png：慢时间滤波的跨脉冲寄存器分块与线性散斑缓存示意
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


def draw_lines(draw, x, y, lines, pt=7.6, color=INK, line_gap=1.28, max_w=None):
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


def polyline_arrow(draw, pts, color=INK, width=2.0, head_len=14, head_w=7.5):
    w_px = max(2, round(width * S))
    for i in range(len(pts) - 2):
        draw.line([pt_xy(*pts[i]), pt_xy(*pts[i + 1])], fill=color, width=w_px)
    arrow(draw, pts[-2][0], pts[-2][1], pts[-1][0], pts[-1][1],
          color=color, width=width, head_len=head_len, head_w=head_w)


def draw_dots(draw, cx, cy, color=INK):
    for dx in (-15, 0, 15):
        draw.ellipse([pt_xy(cx + dx - 3, cy - 3), pt_xy(cx + dx + 3, cy + 3)], fill=color)


def make_fig3_9():
    """图3.9：慢时间滤波的跨脉冲寄存器分块与线性散斑缓存示意"""
    H_PX = 1440
    img, draw, _, _ = xdu.new_canvas(H_PX * 2.54 / 300.0)

    # =========================================================================
    # 子图 (a)：连续 Q 个脉冲的慢时间 FIR 滑窗重叠
    # =========================================================================
    p1_y, p1_h = 18, 558
    rect(draw, 18, p1_y, 1618, p1_h, "#FAFBFD", "#B6C6D6", width=1.8, radius=16)

    # 白噪声时间轴（顶部水平带）
    x0 = 330
    y_w = 122
    wh = 64
    cells = [
        (210, "[i]m[/i]−[i]L[/i]+1"),
        (210, "[i]m[/i]−[i]L[/i]+2"),
        (86, None),
        (170, "[i]m[/i]"),
        (184, "[i]m[/i]+1"),
        (86, None),
        (246, "[i]m[/i]+[i]Q[/i]−1"),
    ]
    total_w = sum(c[0] for c in cells)
    draw_lines(draw, 174, y_w, ["互异白噪声输入", "共 [i]L[/i]+[i]Q[/i]−1 项"], pt=7.5, color=INK, max_w=260)

    # 顶部总跨度括号线
    br_y = 56
    draw.line([pt_xy(x0, br_y + 18), pt_xy(x0, br_y), pt_xy(x0 + total_w, br_y), pt_xy(x0 + total_w, br_y + 18)],
              fill=BLUE, width=round(1.9 * S))
    rect(draw, x0 + total_w / 2 - 306, br_y - 19, 612, 38, "#FAFBFD", BLUE, width=1.4, radius=6)
    draw_txt(draw, x0 + total_w / 2, br_y, "单次重建 [i]L[/i]+[i]Q[/i]−1 个白噪声（替代 [i]Q[/i]·[i]L[/i] 次）", pt=7.2, color=BLUE, max_w=594)

    cx = x0
    bounds = []
    for cw, lbl in cells:
        bg = GREEN_BG if lbl not in ("[i]m[/i]−[i]L[/i]+1", "[i]m[/i]+[i]Q[/i]−1") else ORANGE_BG
        ed = GREEN if bg == GREEN_BG else ORANGE
        rect(draw, cx + 3, y_w - wh / 2, cw - 6, wh, bg, ed, width=1.8, radius=6)
        if lbl is not None:
            draw_txt(draw, cx + cw / 2, y_w, "[i]w[/i](" + lbl + ")", pt=7.2, color=ed, max_w=cw - 14)
        else:
            draw_dots(draw, cx + cw / 2, y_w, ed)
        bounds.append((cx, cx + cw))
        cx += cw

    # 先绘制垂直对齐参考虚线，确保位于窗口条底层不遮挡文字
    xdu.draw_dashed_line(draw, (bounds[1][0] + 4) * S, (y_w + wh / 2 + 4) * S, (bounds[1][0] + 4) * S, 496 * S, fill=GREEN, width=2, dash=10, gap=8)
    xdu.draw_dashed_line(draw, (bounds[3][1] - 4) * S, (y_w + wh / 2 + 4) * S, (bounds[3][1] - 4) * S, 496 * S, fill=GREEN, width=2, dash=10, gap=8)

    # 三条错位滑动窗口条：y(m), y(m+1), ..., y(m+Q-1)
    rows = [
        (246, "[i]y[/i][sub][i]j,i[/i][/sub]([i]m[/i])", bounds[0][0] + 4, bounds[3][1] - 4, BLUE_BG, BLUE),
        (338, "[i]y[/i][sub][i]j,i[/i][/sub]([i]m[/i]+1)", bounds[1][0] + 4, bounds[4][1] - 4, BLUE_BG, BLUE),
        (468, "[i]y[/i][sub][i]j,i[/i][/sub]([i]m[/i]+[i]Q[/i]−1)", bounds[2][0] + 4, bounds[6][1] - 4, "#DCEAF7", BLUE),
    ]
    for ry, rlbl, rx1, rx2, rbg, red in rows:
        draw_txt(draw, 174, ry, rlbl, pt=8.0, color=BLUE, max_w=250)
        rect(draw, rx1, ry - 27, rx2 - rx1, 54, rbg, red, width=1.9, radius=8)
        draw_txt(draw, (rx1 + rx2) / 2, ry, "长度 [i]L[/i] 的 FIR 滤波窗口（共享中间历史样本）", pt=7.2, color=BLUE, max_w=rx2 - rx1 - 18)

    # 竖向省略点表示 m+2 .. m+Q-2
    for dy in (-14, 0, 14):
        draw.ellipse([pt_xy(174 - 3, 404 + dy - 3), pt_xy(174 + 3, 404 + dy + 3)], fill=BLUE)
        draw.ellipse([pt_xy(890 - 3, 404 + dy - 3), pt_xy(890 + 3, 404 + dy + 3)], fill=BLUE)

    draw_txt(draw, 827, p1_y + p1_h - 26, "(a) 连续 [i]Q[/i] 个脉冲的慢时间 FIR 滑动窗口重叠关系", pt=8.8, color=INK)

    # =========================================================================
    # 子图 (b)：单线程寄存器分块计算与跨脉冲线性散斑缓存机制
    # =========================================================================
    p2_y, p2_h = 602, 820
    rect(draw, 18, p2_y, 1618, p2_h, "#FAFBFD", "#B6C6D6", width=1.8, radius=16)

    # 左侧大框：单线程片上寄存器分块刷新（缓存未命中时执行）
    reg_x, reg_y, reg_w, reg_h = 54, p2_y + 66, 686, 650
    rect(draw, reg_x, reg_y, reg_w, reg_h, "#F1FBF6", GREEN, width=2.0, radius=12)
    b_w = 576
    rect(draw, reg_x + (reg_w - b_w) / 2, reg_y - 22, b_w, 42, "white", GREEN, width=1.6, radius=7)
    draw_txt(draw, reg_x + reg_w / 2, reg_y - 1, "线程内寄存器分块刷新（未命中时执行）", pt=7.2, color=GREEN, max_w=b_w - 20)

    # 框 1：Philox 偶/奇成对白噪声
    r1 = (reg_x + 38, reg_y + 48, 610, 96)
    rect(draw, *r1, "white", INK, width=1.8, radius=8)
    draw_lines(draw, r1[0] + r1[2] / 2, r1[1] + r1[3] / 2, [
        "Philox 成对采样（[i]k[/i] = 1−[i]Q[/i] 至 [i]L[/i]−1）",
        "生成相邻时刻白噪声，依次送入移位窗口",
    ], pt=7.2, color=INK, max_w=r1[2] - 24)

    # 框 2：寄存器移位窗口 W[0..Q-1]
    r2 = (reg_x + 38, reg_y + 196, 610, 114)
    rect(draw, *r2, ORANGE_BG, ORANGE, width=1.9, radius=8)
    draw_txt(draw, r2[0] + r2[2] / 2, r2[1] + 24, "寄存器移位窗口 [i]W[/i][0 … [i]Q[/i]−1]", pt=7.4, color=ORANGE, max_w=r2[2] - 20)
    w_cells = ["[i]W[/i][0]", "[i]W[/i][1]", "…", "[i]W[/i][[i]Q[/i]−1]"]
    wcw = 132
    wx0 = r2[0] + (r2[2] - 4 * wcw) / 2
    for idx, wl in enumerate(w_cells):
        rect(draw, wx0 + idx * wcw + 5, r2[1] + 48, wcw - 10, 50, "white", ORANGE, width=1.6, radius=6)
        draw_txt(draw, wx0 + idx * wcw + wcw / 2, r2[1] + 73, wl, pt=7.2, color=ORANGE, max_w=wcw - 16)

    # 框 3：常量内存读取 h(k) 并同步更新 Q 个累加器
    r3 = (reg_x + 38, reg_y + 362, 610, 96)
    rect(draw, *r3, BLUE_BG, BLUE, width=1.9, radius=8)
    draw_lines(draw, r3[0] + r3[2] / 2, r3[1] + r3[3] / 2, [
        "从常量内存读 1 次系数 [i]h[/i]([i]k[/i])（[i]k[/i] ≥ 0）",
        "同步乘加更新全部 [i]Q[/i] 个复累加器",
    ], pt=7.2, color=BLUE, max_w=r3[2] - 24)

    # 框 4：Q 个复累加器 Y[0..Q-1]
    r4 = (reg_x + 38, reg_y + 510, 610, 112)
    rect(draw, *r4, GREEN_BG, GREEN, width=1.9, radius=8)
    draw_txt(draw, r4[0] + r4[2] / 2, r4[1] + 24, "寄存器复累加器 [i]Y[/i][0 … [i]Q[/i]−1]", pt=7.4, color=GREEN, max_w=r4[2] - 20)
    y_cells = ["[i]y[/i]([i]m[/i])", "[i]y[/i]([i]m[/i]+1)", "…", "[i]y[/i]([i]m[/i]+[i]Q[/i]−1)"]
    ycw = 138
    yx0 = r4[0] + (r4[2] - 4 * ycw) / 2
    for idx, yl in enumerate(y_cells):
        rect(draw, yx0 + idx * ycw + 5, r4[1] + 48, ycw - 10, 50, "white", GREEN, width=1.6, radius=6)
        draw_txt(draw, yx0 + idx * ycw + ycw / 2, r4[1] + 73, yl, pt=7.0, color=GREEN, max_w=ycw - 14)

    # 左侧竖向连接箭头
    reg_cx = reg_x + reg_w / 2
    arrow(draw, reg_cx, r1[1] + r1[3] + 3, reg_cx, r2[1] - 3, color=INK, width=2.1)
    arrow(draw, reg_cx, r2[1] + r2[3] + 3, reg_cx, r3[1] - 3, color=INK, width=2.1)
    arrow(draw, reg_cx, r3[1] + r3[3] + 3, reg_cx, r4[1] - 3, color=INK, width=2.1)

    # 右侧：跨脉冲缓存槽位 + 命中复用与逐脉冲解耦调制
    rx = 852
    rw = 744

    # 顶右框：活动方位线性散斑分块缓存（全局显存）
    c1 = (rx, p2_y + 92, rw, 166)
    rect(draw, *c1, BLUE_BG, BLUE, width=2.0, radius=10)
    draw_lines(draw, c1[0] + c1[2] / 2, c1[1] + 42, [
        "设备端线性散斑分块缓存（容量 [i]N[/i][sub]a[/sub]·[i]Q[/i]·[i]M[/i]·[i]b[/i][sub]c[/sub]）",
        "布局：[物理方位槽位][块内脉冲偏移][散射距离格]",
    ], pt=7.3, color=BLUE, max_w=c1[2] - 24)

    scw = 230
    sx0 = c1[0] + (c1[2] - 3 * scw) / 2
    for idx, sl in enumerate(["槽位 0 ([i]j[/i][sub]0[/sub])", "槽位 1 ([i]j[/i][sub]1[/sub])", "槽位 2 ([i]j[/i][sub]2[/sub])"]):
        rect(draw, sx0 + idx * scw + 6, c1[1] + 92, scw - 12, 54, "white", BLUE, width=1.6, radius=6)
        draw_txt(draw, sx0 + idx * scw + scw / 2, c1[1] + 119, sl, pt=7.1, color=BLUE, max_w=scw - 20)

    # 中右框：跨脉冲缓存命中判定
    c2 = (rx, p2_y + 340, rw, 128)
    rect(draw, *c2, ORANGE_BG, ORANGE, width=1.9, radius=10)
    draw_lines(draw, c2[0] + c2[2] / 2, c2[1] + c2[3] / 2, [
        "主机维护槽位元数据（方位 [i]j[/i]、起始脉冲 [i]m[/i][sub]0[/sub]、种子 [i]η[/i]）",
        "命中条件：方位匹配且 0 ≤ [i]m[/i] − [i]m[/i][sub]0[/sub] < [i]Q[/i]",
        "命中直接读出 [i]y[/i][sub][i]j,i[/i][/sub]([i]m[/i])，省去白噪声重建与滤波",
    ], pt=7.1, color=ORANGE, line_gap=1.34, max_w=c2[2] - 26)

    # 底右框：当前脉冲实时调制（解耦隔离）
    c3 = (rx, p2_y + 550, rw, 152)
    rect(draw, *c3, GREEN_BG, GREEN, width=2.0, radius=10)
    draw_lines(draw, c3[0] + c3[2] / 2, c3[1] + c3[3] / 2, [
        "当前脉冲实时调制（不提前缓存）",
        "1. 幅度非线性变换或 K 分布纹理实时更新",
        "2. 施加当前指向 [i]θ[/i][sub]a[/sub]([i]t[/i][sub][i]m[/i][/sub]) 的方位方向图加权",
    ], pt=7.1, color=GREEN, line_gap=1.38, max_w=c3[2] - 26)

    # 左右之间连接箭头
    # 从 Y[0..Q-1] 写入顶部缓存（经中间通道上行）
    ch_x = 796
    polyline_arrow(draw, [(r4[0] + r4[2] + 4, r4[1] + r4[3] / 2), (ch_x, r4[1] + r4[3] / 2), (ch_x, c1[1] + c1[3] / 2), (c1[0] - 4, c1[1] + c1[3] / 2)], color=GREEN, width=2.2)
    rect(draw, ch_x - 44, p2_y + 394, 88, 72, "#FAFBFD", GREEN, width=1.4, radius=6)
    draw_lines(draw, ch_x, p2_y + 430, ["写入", "缓存"], pt=7.0, color=GREEN, max_w=78)

    # 右侧向下连接：缓存 -> 命中判定 -> 当前脉冲实时调制
    rcx = rx + rw / 2
    arrow(draw, rcx, c1[1] + c1[3] + 3, rcx, c2[1] - 3, color=BLUE, width=2.1)
    draw_txt(draw, rcx + 18, (c1[1] + c1[3] + c2[1]) / 2, "合并读取 [i]y[/i][sub][i]j,i[/i][/sub]([i]m[/i])", pt=7.1, color=BLUE, anchor="lm", max_w=320)
    arrow(draw, rcx, c2[1] + c2[3] + 3, rcx, c3[1] - 3, color=GREEN, width=2.1)
    draw_txt(draw, rcx + 18, (c2[1] + c2[3] + c3[1]) / 2, "送入当前脉冲处理", pt=7.1, color=GREEN, anchor="lm", max_w=320)

    draw_txt(draw, 827, p2_y + p2_h - 28, "(b) 线程内寄存器分块刷新与跨脉冲线性散斑缓存解耦机制", pt=8.8, color=INK)

    xdu.save_figure(img, HERE / "fig3_9.png")


if __name__ == "__main__":
    make_fig3_9()
