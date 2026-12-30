r"""
第三章 3.3 节独立配图统一生成脚本（300 DPI，西电五号宋体 + Times New Roman）
输出 10 幅结构清晰、单图聚焦单一机制的独立配图：
- fig3_8.png ：基准链路与设备端驻留链路的数据传输对比（3.3.1）
- fig3_9.png ：基于前缀计数的有效距离窗融合卷积索引示意（3.3.1）
- fig3_10.png：连续 Q 个脉冲的慢时间 FIR 滑动窗口重叠关系（3.3.2）
- fig3_11.png：线程内寄存器分块滤波与跨脉冲线性散斑缓存机制（3.3.2）
- fig3_12.png：分离双核函数与融合单核函数的数据通路对比（3.3.3）
- fig3_13.png：线程块内共享内存 SoA 无存储体冲突布局与方位归约（3.3.3）
- fig3_14.png：双缓冲槽位隔离与双非阻塞流协同架构（3.3.4）
- fig3_15.png：同步串行与双流双缓冲异步流水线执行时序对比（3.3.4）
- fig3_16.png：传统流式多次发射与 CUDA Graph 免更新间接发射对比（3.3.5）
- fig3_17.png：双槽固化计算图拓扑与跨槽事件同步机制（3.3.5）
"""
import argparse
import sys
from pathlib import Path

STYLE_DIR = Path(__file__).resolve().parent.parent / "common"
sys.path.insert(0, str(STYLE_DIR))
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


def dashed_rect(draw, x, y, w, h, fill, outline=GRAY, width=1.6, dash=10, gap=7):
    draw.rectangle([pt_xy(x, y), pt_xy(x + w, y + h)], fill=fill)
    w_px = max(1, round(width * S))
    xdu.draw_dashed_line(draw, x * S, y * S, (x + w) * S, y * S, fill=outline, width=w_px, dash=dash, gap=gap)
    xdu.draw_dashed_line(draw, (x + w) * S, y * S, (x + w) * S, (y + h) * S, fill=outline, width=w_px, dash=dash, gap=gap)
    xdu.draw_dashed_line(draw, (x + w) * S, (y + h) * S, x * S, (y + h) * S, fill=outline, width=w_px, dash=dash, gap=gap)
    xdu.draw_dashed_line(draw, x * S, (y + h) * S, x * S, y * S, fill=outline, width=w_px, dash=dash, gap=gap)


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


def polyline_arrow(draw, pts, color=INK, width=2.0, head_len=13, head_w=7.0):
    w_px = max(2, round(width * S))
    for i in range(len(pts) - 2):
        draw.line([pt_xy(*pts[i]), pt_xy(*pts[i + 1])], fill=color, width=w_px)
    arrow(draw, pts[-2][0], pts[-2][1], pts[-1][0], pts[-1][1],
          color=color, width=width, head_len=head_len, head_w=head_w)


def draw_dots(draw, cx, cy, color=INK):
    for dx in (-14, 0, 14):
        draw.ellipse([pt_xy(cx + dx - 3, cy - 3), pt_xy(cx + dx + 3, cy + 3)], fill=color)


# =============================================================================
# 图3.8：基准链路与设备端驻留链路的数据传输对比（3.3.1）
# =============================================================================
def make_fig3_8(out_dir: Path):
    H_PX = 490
    img, draw, _, _ = xdu.new_canvas(H_PX * 2.54 / 300.0)
    rect(draw, 18, 18, 1618, H_PX - 36, "#FAFBFD", "#B6C6D6", width=1.8, radius=16)

    # 上行：基准实现
    y_base = 118
    bh = 104
    draw_lines(draw, 84, y_base, ["基准", "链路"], pt=8.4, color=ORANGE, max_w=108)

    b1 = (146, y_base - bh / 2, 238, bh)
    b2 = (540, y_base - bh / 2, 246, bh)
    b3 = (944, y_base - bh / 2, 266, bh)
    b4 = (1368, y_base - bh / 2, 242, bh)

    rect(draw, *b1, GREEN_BG, GREEN, width=1.9, radius=8)
    draw_lines(draw, b1[0] + b1[2] / 2, y_base, ["GPU 核函数 2", "输出 [i]c[/i][sub][i]i[/i][/sub]([i]m[/i])"], pt=7.6, color=GREEN, max_w=b1[2] - 20)

    rect(draw, *b2, ORANGE_BG, ORANGE, width=1.9, radius=8)
    draw_lines(draw, b2[0] + b2[2] / 2, y_base, ["CPU 距离映射", "生成 [i]h[/i][sub]c[/sub]([i]m[/i], [i]k[/i])"], pt=7.6, color=ORANGE, max_w=b2[2] - 20)

    rect(draw, *b3, GREEN_BG, GREEN, width=1.9, radius=8)
    draw_lines(draw, b3[0] + b3[2] / 2, y_base, ["GPU 核函数 3", "快时间稠密卷积"], pt=7.6, color=GREEN, max_w=b3[2] - 20)

    rect(draw, *b4, BLUE_BG, BLUE, width=1.9, radius=8)
    draw_lines(draw, b4[0] + b4[2] / 2, y_base, ["CPU 接收回波", "[i]s[/i][sub]c[/sub]([i]m[/i], [i]k[/i])"], pt=7.6, color=BLUE, max_w=b4[2] - 20)

    arrow(draw, b1[0] + b1[2] + 4, y_base, b2[0] - 4, y_base, color=ORANGE, width=2.2)
    draw_txt(draw, (b1[0] + b1[2] + b2[0]) / 2, y_base - 26, "D2H 回传", pt=7.2, color=ORANGE, max_w=148)
    draw_txt(draw, (b1[0] + b1[2] + b2[0]) / 2, y_base + 26, "[i]M[/i]·[i]b[/i][sub]c[/sub]", pt=7.4, color=ORANGE, max_w=148)

    arrow(draw, b2[0] + b2[2] + 4, y_base, b3[0] - 4, y_base, color=ORANGE, width=2.2)
    draw_txt(draw, (b2[0] + b2[2] + b3[0]) / 2, y_base - 26, "H2D 上传", pt=7.2, color=ORANGE, max_w=150)
    draw_txt(draw, (b2[0] + b2[2] + b3[0]) / 2, y_base + 26, "[i]N[/i]·[i]b[/i][sub]c[/sub]", pt=7.4, color=ORANGE, max_w=150)

    arrow(draw, b3[0] + b3[2] + 4, y_base, b4[0] - 4, y_base, color=INK, width=2.2)
    draw_txt(draw, (b3[0] + b3[2] + b4[0]) / 2, y_base - 26, "D2H 回传", pt=7.2, color=INK, max_w=150)

    xdu.draw_dashed_line(draw, 44 * S, 208 * S, 1608 * S, 208 * S, fill="#C5D2DF", width=2, dash=12, gap=9)

    # 下行：设备端驻留融合链路
    y_opt = 348
    draw_lines(draw, 84, y_opt, ["优化", "链路"], pt=8.4, color=GREEN, max_w=108)

    gpu_box_x, gpu_box_y, gpu_box_w, gpu_box_h = 146, y_opt - 82, 1064, 168
    rect(draw, gpu_box_x, gpu_box_y, gpu_box_w, gpu_box_h, "#F1FBF6", GREEN, width=2.0, radius=12)
    badge_w = 576
    rect(draw, gpu_box_x + (gpu_box_w - badge_w) / 2, gpu_box_y - 22, badge_w, 42, "white", GREEN, width=1.6, radius=7)
    draw_txt(draw, gpu_box_x + gpu_box_w / 2, gpu_box_y - 1, "GPU 显存驻留（消除中间 PCIe 往返）", pt=7.4, color=GREEN, max_w=badge_w - 20)

    o1 = (170, y_opt - 42, 244, 102)
    o2 = (494, y_opt - 42, 692, 102)
    o3 = (1368, y_opt - 42, 242, 102)

    rect(draw, *o1, GREEN_BG, GREEN, width=1.9, radius=8)
    draw_lines(draw, o1[0] + o1[2] / 2, y_opt + 9, ["GPU 核函数 2", "[i]c[/i][sub][i]i[/i][/sub]([i]m[/i]) 驻留显存"], pt=7.6, color=GREEN, max_w=o1[2] - 20)

    rect(draw, *o2, "#FFFFFF", GREEN, width=2.0, radius=8)
    draw_lines(
        draw, o2[0] + o2[2] / 2, y_opt + 9,
        [
            "有效距离窗融合卷积核函数",
            "按表 [i]P[/i]、[i]r[/i]、[i]b[/i] 跳过零值，直接输出 [i]s[/i][sub]c[/sub]([i]m[/i], [i]k[/i])",
        ],
        pt=7.3, color=INK, line_gap=1.32, max_w=o2[2] - 24,
    )

    rect(draw, *o3, BLUE_BG, BLUE, width=1.9, radius=8)
    draw_lines(draw, o3[0] + o3[2] / 2, y_opt + 9, ["CPU 接收回波", "[i]s[/i][sub]c[/sub]([i]m[/i], [i]k[/i])"], pt=7.6, color=BLUE, max_w=o3[2] - 20)

    arrow(draw, o1[0] + o1[2] + 4, y_opt + 9, o2[0] - 4, y_opt + 9, color=GREEN, width=2.2)
    arrow(draw, gpu_box_x + gpu_box_w + 4, y_opt + 9, o3[0] - 4, y_opt + 9, color=INK, width=2.2)
    draw_txt(draw, (gpu_box_x + gpu_box_w + o3[0]) / 2, y_opt - 18, "D2H 回传", pt=7.2, color=INK, max_w=150)
    draw_txt(draw, (gpu_box_x + gpu_box_w + o3[0]) / 2, y_opt + 36, "仅 1 次", pt=7.2, color=GREEN, max_w=150)

    xdu.save_figure(img, out_dir / "fig3_8.png")


# =============================================================================
# 图3.9：基于前缀计数的有效距离窗融合卷积索引示意（3.3.1）
# =============================================================================
def make_fig3_9(out_dir: Path):
    H_PX = 860
    img, draw, _, _ = xdu.new_canvas(H_PX * 2.54 / 300.0)
    rect(draw, 18, 18, 1618, H_PX - 36, "#FAFBFD", "#B6C6D6", width=1.8, radius=16)

    draw_txt(
        draw, 827, 56,
        "算例：[i]N[/i] = 8，[i]N[/i][sub]tx[/sub] = 3，有效位置 [i]b[/i] = [0, 2, 5, 7]，计算输出 [i]s[/i][sub]c[/sub]([i]m[/i], 6)",
        pt=7.9, color=BLUE, max_w=1540,
    )

    # 行 1：快时间采样轴 k = 0..7
    x0 = 264
    cw = 166
    y_k = 204
    ch = 78

    draw_lines(draw, 138, y_k, ["快时间采样轴", "[i]k[/i] = 0, 1, …, 7"], pt=7.6, color=INK, max_w=212)

    valid_map = {0: 0, 2: 1, 5: 2, 7: 3}
    win_x1 = x0 + 4 * cw - 6
    win_x2 = x0 + 7 * cw + 6
    rect(draw, win_x1, y_k - ch / 2 - 22, win_x2 - win_x1, ch + 40, "#FFF7EE", ORANGE, width=2.0, radius=10)
    wb_w = 430
    rect(draw, (win_x1 + win_x2 - wb_w) / 2, y_k - ch / 2 - 64, wb_w, 38, "white", ORANGE, width=1.5, radius=7)
    draw_txt(draw, (win_x1 + win_x2) / 2, y_k - ch / 2 - 45, "输出 [i]k[/i] = 6 的有效距离窗 [4, 6]", pt=7.3, color=ORANGE, max_w=wb_w - 20)

    for k in range(8):
        cx = x0 + k * cw
        if k in valid_map:
            q = valid_map[k]
            rect(draw, cx + 6, y_k - ch / 2, cw - 12, ch, GREEN_BG, GREEN, width=2.0, radius=7)
            draw_lines(draw, cx + cw / 2, y_k, [f"[i]k[/i] = {k}", f"有效([i]q[/i]={q})"], pt=7.1, color=GREEN, line_gap=1.24, max_w=cw - 20)
        else:
            dashed_rect(draw, cx + 6, y_k - ch / 2, cw - 12, ch, GRAY_BG, "#8C9EAE", width=1.6, dash=8, gap=6)
            draw_lines(draw, cx + cw / 2, y_k, [f"[i]k[/i] = {k}", "结构零值"], pt=7.1, color=GRAY, line_gap=1.24, max_w=cw - 20)

    # 行 2：前缀计数数组 P[0..8]
    y_p = 408
    pw = 148
    px0 = 264
    ph = 64
    draw_lines(draw, 138, y_p, ["前缀计数数组", "[i]P[/i][0 … 8]"], pt=7.6, color=BLUE, max_w=212)

    p_vals = [0, 1, 1, 2, 2, 2, 3, 3, 4]
    for idx, val in enumerate(p_vals):
        cx = px0 + idx * pw
        is_bound = idx in (4, 7)
        bg = ORANGE_BG if is_bound else BLUE_BG
        ed = ORANGE if is_bound else BLUE
        rect(draw, cx + 5, y_p - ph / 2, pw - 10, ph, bg, ed, width=2.1 if is_bound else 1.6, radius=6)
        draw_txt(draw, cx + pw / 2, y_p - ph / 2 - 22, f"[i]P[/i][{idx}]", pt=7.4, color=ed, max_w=pw - 12)
        draw_txt(draw, cx + pw / 2, y_p, str(val), pt=8.8, color=ed, max_w=pw - 12)

    p4_cx = px0 + 4 * pw + pw / 2
    p7_cx = px0 + 7 * pw + pw / 2
    draw_txt(draw, p4_cx, y_p + ph / 2 + 26, "[i]P[/i][[i]k[/i][sub]start[/sub]] = 2", pt=7.3, color=ORANGE, max_w=220)
    draw_txt(draw, p7_cx, y_p + ph / 2 + 26, "[i]P[/i][[i]k[/i] + 1] = 3", pt=7.3, color=ORANGE, max_w=220)

    # 行 3：压缩索引表 + 单线程逆序融合乘加框
    y_tbl = 702
    draw_lines(draw, 138, y_tbl, ["压缩索引表", "([i]r[/i][[i]q[/i]], [i]b[/i][[i]q[/i]])"], pt=7.6, color=GREEN, max_w=212)

    qw = 148
    qx0 = 264
    qh = 112
    b_vals = [0, 2, 5, 7]

    for q in range(4):
        cx = qx0 + q * qw
        is_hit = (q == 2)
        bg = "#D7F2E6" if is_hit else "white"
        ed = GREEN if is_hit else PANEL_EDGE
        rect(draw, cx + 6, y_tbl - qh / 2, qw - 12, qh, bg, ed, width=2.5 if is_hit else 1.7, radius=8)
        draw_txt(draw, cx + qw / 2, y_tbl - qh / 2 - 24, f"[i]q[/i] = {q}", pt=7.5, color=ed, max_w=qw - 16)
        draw_lines(
            draw, cx + qw / 2, y_tbl,
            [f"[i]r[/i][{q}]", f"[i]b[/i][{q}] = {b_vals[q]}"],
            pt=7.5, color=GREEN if is_hit else INK, line_gap=1.34, max_w=qw - 20,
        )

    q2_cx = qx0 + 2 * qw + qw / 2
    route_y = 538
    polyline_arrow(draw, [(p4_cx, y_p + ph / 2 + 46), (p4_cx, route_y), (q2_cx - 24, route_y), (q2_cx - 24, y_tbl - qh / 2 - 44)], color=ORANGE, width=2.1)
    polyline_arrow(draw, [(p7_cx, y_p + ph / 2 + 46), (p7_cx, route_y), (q2_cx + 24, route_y), (q2_cx + 24, y_tbl - qh / 2 - 44)], color=ORANGE, width=2.1)

    rb_w = 384
    rb_cx = (p4_cx + p7_cx) / 2
    rect(draw, rb_cx - rb_w / 2, route_y - 21, rb_w, 42, "white", ORANGE, width=1.5, radius=7)
    draw_txt(draw, rb_cx, route_y, "[i]O[/i](1) 查表得非零区间 [2, 3)", pt=7.3, color=ORANGE, max_w=rb_w - 20)

    calc_x, calc_y, calc_w, calc_h = 984, y_tbl - 84, 616, 168
    rect(draw, calc_x, calc_y, calc_w, calc_h, BLUE_BG, BLUE, width=2.0, radius=10)
    draw_lines(
        draw, calc_x + calc_w / 2, y_tbl,
        [
            "单线程融合乘加（按 [i]q[/i] 逆序遍历）",
            "[i]s[/i][sub]c[/sub]([i]m[/i], 6) = [i]c[/i][sub][i]r[/i][2][/sub]([i]m[/i])·[i]u[/i](6 − 5) = [i]c[/i][sub][i]r[/i][2][/sub]([i]m[/i])·[i]u[/i](1)",
            "跳过 [i]k[/i] = 4, 6 零值，波形延迟索引递增",
        ],
        pt=7.2, color=BLUE, line_gap=1.42, max_w=calc_w - 28,
    )

    arrow(draw, qx0 + 4 * qw + 6, y_tbl, calc_x - 6, y_tbl, color=GREEN, width=2.2)
    draw_txt(draw, (qx0 + 4 * qw + calc_x) / 2, y_tbl - 26, "直接读取", pt=6.8, color=GREEN, max_w=118)

    xdu.save_figure(img, out_dir / "fig3_9.png")


# =============================================================================
# 图3.10：连续 Q 个脉冲的慢时间 FIR 滑动窗口重叠关系（3.3.2）
# =============================================================================
def make_fig3_10(out_dir: Path):
    H_PX = 540
    img, draw, _, _ = xdu.new_canvas(H_PX * 2.54 / 300.0)
    rect(draw, 18, 18, 1618, H_PX - 36, "#FAFBFD", "#B6C6D6", width=1.8, radius=16)

    x0 = 330
    y_w = 132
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

    br_y = 64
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

    # 垂直对齐辅助虚线放在窗口底层
    xdu.draw_dashed_line(draw, (bounds[1][0] + 4) * S, (y_w + wh / 2 + 4) * S, (bounds[1][0] + 4) * S, 496 * S, fill=GREEN, width=2, dash=10, gap=8)
    xdu.draw_dashed_line(draw, (bounds[3][1] - 4) * S, (y_w + wh / 2 + 4) * S, (bounds[3][1] - 4) * S, 496 * S, fill=GREEN, width=2, dash=10, gap=8)

    rows = [
        (254, "[i]y[/i][sub][i]j,i[/i][/sub]([i]m[/i])", bounds[0][0] + 4, bounds[3][1] - 4, BLUE_BG, BLUE),
        (344, "[i]y[/i][sub][i]j,i[/i][/sub]([i]m[/i]+1)", bounds[1][0] + 4, bounds[4][1] - 4, BLUE_BG, BLUE),
        (468, "[i]y[/i][sub][i]j,i[/i][/sub]([i]m[/i]+[i]Q[/i]−1)", bounds[2][0] + 4, bounds[6][1] - 4, "#DCEAF7", BLUE),
    ]
    for ry, rlbl, rx1, rx2, rbg, red in rows:
        draw_txt(draw, 174, ry, rlbl, pt=8.0, color=BLUE, max_w=250)
        rect(draw, rx1, ry - 27, rx2 - rx1, 54, rbg, red, width=1.9, radius=8)
        draw_txt(draw, (rx1 + rx2) / 2, ry, "长度 [i]L[/i] 的 FIR 滤波窗口（共享中间历史样本）", pt=7.2, color=BLUE, max_w=rx2 - rx1 - 18)

    for dy in (-14, 0, 14):
        draw.ellipse([pt_xy(174 - 3, 406 + dy - 3), pt_xy(174 + 3, 406 + dy + 3)], fill=BLUE)
        draw.ellipse([pt_xy(890 - 3, 406 + dy - 3), pt_xy(890 + 3, 406 + dy + 3)], fill=BLUE)

    xdu.save_figure(img, out_dir / "fig3_10.png")


# =============================================================================
# 图3.11：线程内寄存器分块滤波与跨脉冲线性散斑缓存机制（3.3.2）
# =============================================================================
def make_fig3_11(out_dir: Path):
    H_PX = 780
    img, draw, _, _ = xdu.new_canvas(H_PX * 2.54 / 300.0)
    rect(draw, 18, 18, 1618, H_PX - 36, "#FAFBFD", "#B6C6D6", width=1.8, radius=16)

    # 左侧大框：单线程片上寄存器分块刷新
    reg_x, reg_y, reg_w, reg_h = 54, 72, 686, 650
    rect(draw, reg_x, reg_y, reg_w, reg_h, "#F1FBF6", GREEN, width=2.0, radius=12)
    b_w = 576
    rect(draw, reg_x + (reg_w - b_w) / 2, reg_y - 22, b_w, 42, "white", GREEN, width=1.6, radius=7)
    draw_txt(draw, reg_x + reg_w / 2, reg_y - 1, "线程内寄存器分块刷新（未命中时执行）", pt=7.2, color=GREEN, max_w=b_w - 20)

    r1 = (reg_x + 38, reg_y + 48, 610, 96)
    rect(draw, *r1, "white", INK, width=1.8, radius=8)
    draw_lines(draw, r1[0] + r1[2] / 2, r1[1] + r1[3] / 2, [
        "Philox 成对采样（[i]k[/i] = 1−[i]Q[/i] 至 [i]L[/i]−1）",
        "生成相邻时刻白噪声，依次送入移位窗口",
    ], pt=7.2, color=INK, max_w=r1[2] - 24)

    r2 = (reg_x + 38, reg_y + 196, 610, 114)
    rect(draw, *r2, ORANGE_BG, ORANGE, width=1.9, radius=8)
    draw_txt(draw, r2[0] + r2[2] / 2, r2[1] + 24, "寄存器移位窗口 [i]W[/i][0 … [i]Q[/i]−1]", pt=7.4, color=ORANGE, max_w=r2[2] - 20)
    w_cells = ["[i]W[/i][0]", "[i]W[/i][1]", "…", "[i]W[/i][[i]Q[/i]−1]"]
    wcw = 132
    wx0 = r2[0] + (r2[2] - 4 * wcw) / 2
    for idx, wl in enumerate(w_cells):
        rect(draw, wx0 + idx * wcw + 5, r2[1] + 48, wcw - 10, 50, "white", ORANGE, width=1.6, radius=6)
        draw_txt(draw, wx0 + idx * wcw + wcw / 2, r2[1] + 73, wl, pt=7.2, color=ORANGE, max_w=wcw - 16)

    r3 = (reg_x + 38, reg_y + 362, 610, 96)
    rect(draw, *r3, BLUE_BG, BLUE, width=1.9, radius=8)
    draw_lines(draw, r3[0] + r3[2] / 2, r3[1] + r3[3] / 2, [
        "从常量内存读 1 次系数 [i]h[/i]([i]k[/i])（[i]k[/i] ≥ 0）",
        "同步乘加更新全部 [i]Q[/i] 个复累加器",
    ], pt=7.2, color=BLUE, max_w=r3[2] - 24)

    r4 = (reg_x + 38, reg_y + 510, 610, 112)
    rect(draw, *r4, GREEN_BG, GREEN, width=1.9, radius=8)
    draw_txt(draw, r4[0] + r4[2] / 2, r4[1] + 24, "寄存器复累加器 [i]Y[/i][0 … [i]Q[/i]−1]", pt=7.4, color=GREEN, max_w=r4[2] - 20)
    y_cells = [(126, "[i]y[/i]([i]m[/i])"), (152, "[i]y[/i]([i]m[/i]+1)"), (88, "…"), (196, "[i]y[/i]([i]m[/i]+[i]Q[/i]−1)")]
    yx = r4[0] + (r4[2] - sum(c[0] for c in y_cells)) / 2
    for cw_y, yl in y_cells:
        rect(draw, yx + 5, r4[1] + 48, cw_y - 10, 50, "white", GREEN, width=1.6, radius=6)
        draw_txt(draw, yx + cw_y / 2, r4[1] + 73, yl, pt=7.0, color=GREEN, max_w=cw_y - 14)
        yx += cw_y

    reg_cx = reg_x + reg_w / 2
    arrow(draw, reg_cx, r1[1] + r1[3] + 3, reg_cx, r2[1] - 3, color=INK, width=2.1)
    arrow(draw, reg_cx, r2[1] + r2[3] + 3, reg_cx, r3[1] - 3, color=INK, width=2.1)
    arrow(draw, reg_cx, r3[1] + r3[3] + 3, reg_cx, r4[1] - 3, color=INK, width=2.1)

    # 右侧：跨脉冲缓存槽位 + 命中复用与逐脉冲解耦调制
    rx = 852
    rw = 744

    c1 = (rx, 94, rw, 166)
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

    c2 = (rx, 344, rw, 132)
    rect(draw, *c2, ORANGE_BG, ORANGE, width=1.9, radius=10)
    draw_lines(draw, c2[0] + c2[2] / 2, c2[1] + c2[3] / 2, [
        "主机维护槽位元数据（方位 [i]j[/i]、起始脉冲 [i]m[/i][sub]0[/sub]、种子 [i]η[/i]）",
        "命中条件：方位匹配且 0 ≤ [i]m[/i] − [i]m[/i][sub]0[/sub] < [i]Q[/i]",
        "命中直接读出 [i]y[/i][sub][i]j,i[/i][/sub]([i]m[/i])，省去白噪声重建与滤波",
    ], pt=7.1, color=ORANGE, line_gap=1.34, max_w=c2[2] - 26)

    c3 = (rx, 560, rw, 152)
    rect(draw, *c3, GREEN_BG, GREEN, width=2.0, radius=10)
    draw_lines(draw, c3[0] + c3[2] / 2, c3[1] + c3[3] / 2, [
        "当前脉冲实时调制（不提前缓存）",
        "1. 幅度非线性变换或 K 分布纹理实时更新",
        "2. 施加当前指向 [i]θ[/i][sub]a[/sub]([i]t[/i][sub][i]m[/i][/sub]) 的方位方向图加权",
    ], pt=7.1, color=GREEN, line_gap=1.38, max_w=c3[2] - 26)

    ch_x = 796
    polyline_arrow(draw, [(r4[0] + r4[2] + 4, r4[1] + r4[3] / 2), (ch_x, r4[1] + r4[3] / 2), (ch_x, c1[1] + c1[3] / 2), (c1[0] - 4, c1[1] + c1[3] / 2)], color=GREEN, width=2.2)
    rect(draw, ch_x - 44, 396, 88, 72, "#FAFBFD", GREEN, width=1.4, radius=6)
    draw_lines(draw, ch_x, 432, ["写入", "缓存"], pt=7.0, color=GREEN, max_w=78)

    rcx = rx + rw / 2
    arrow(draw, rcx, c1[1] + c1[3] + 3, rcx, c2[1] - 3, color=BLUE, width=2.1)
    draw_txt(draw, rcx + 18, (c1[1] + c1[3] + c2[1]) / 2, "合并读取 [i]y[/i][sub][i]j,i[/i][/sub]([i]m[/i])", pt=7.1, color=BLUE, anchor="lm", max_w=320)
    arrow(draw, rcx, c2[1] + c2[3] + 3, rcx, c3[1] - 3, color=GREEN, width=2.1)
    draw_txt(draw, rcx + 18, (c2[1] + c2[3] + c3[1]) / 2, "送入当前脉冲处理", pt=7.1, color=GREEN, anchor="lm", max_w=320)

    xdu.save_figure(img, out_dir / "fig3_11.png")


# =============================================================================
# 图3.12：分离双核函数与融合单核函数的数据通路对比（3.3.3）
# =============================================================================
def make_fig3_12(out_dir: Path):
    H_PX = 480
    img, draw, _, _ = xdu.new_canvas(H_PX * 2.54 / 300.0)
    rect(draw, 18, 18, 1618, H_PX - 36, "#FAFBFD", "#B6C6D6", width=1.8, radius=16)

    y1 = 116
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

    xdu.draw_dashed_line(draw, 44 * S, 206 * S, 1608 * S, 206 * S, fill="#C5D2DF", width=2, dash=12, gap=9)

    y2 = 340
    draw_lines(draw, 84, y2, ["融合", "单核"], pt=8.2, color=GREEN, max_w=104)

    fb_x, fb_y, fb_w, fb_h = 150, y2 - 80, 1188, 164
    rect(draw, fb_x, fb_y, fb_w, fb_h, "#F1FBF6", GREEN, width=2.0, radius=12)
    bw_top = 740
    rect(draw, fb_x + (fb_w - bw_top) / 2, fb_y - 22, bw_top, 42, "white", GREEN, width=1.6, radius=7)
    draw_txt(draw, fb_x + fb_w / 2, fb_y - 1, "融合核函数（片上交换，消除 2[i]N[/i][sub]a[/sub][i]M[/i][i]b[/i][sub]c[/sub] 中间流量）", pt=7.2, color=GREEN, max_w=bw_top - 20)

    f1 = (176, y2 - 40, 306, 98)
    f2 = (548, y2 - 40, 344, 98)
    f3 = (958, y2 - 40, 354, 98)
    f4 = (1418, y2 - 40, 188, 98)

    rect(draw, *f1, GREEN_BG, GREEN, width=1.9, radius=8)
    draw_lines(draw, f1[0] + f1[2] / 2, y2 + 9, ["二维线程块 ([i]D[/i][sub][i]x[/i][/sub], [i]N[/i][sub]a[/sub])", "并行求 [i]a[/i][sub][i]j,i[/i][/sub]([i]m[/i])"], pt=7.4, color=GREEN, max_w=f1[2] - 20)

    rect(draw, *f2, "#FFFFFF", GREEN, width=1.9, radius=8)
    draw_lines(draw, f2[0] + f2[2] / 2, y2 + 9, ["写入片上共享内存", "块内栅栏同步"], pt=7.4, color=INK, max_w=f2[2] - 20)

    rect(draw, *f3, GREEN_BG, GREEN, width=1.9, radius=8)
    draw_lines(draw, f3[0] + f3[2] / 2, y2 + 9, ["首行线程 ([i]t[/i][sub][i]y[/i][/sub] = 0)", "按序累加 [i]N[/i][sub]a[/sub] 方位"], pt=7.4, color=GREEN, max_w=f3[2] - 20)

    rect(draw, *f4, BLUE_BG, BLUE, width=1.9, radius=8)
    draw_lines(draw, f4[0] + f4[2] / 2, y2 + 9, ["输出", "[i]c[/i][sub][i]i[/i][/sub]([i]m[/i])"], pt=7.6, color=BLUE, max_w=f4[2] - 18)

    arrow(draw, f1[0] + f1[2] + 4, y2 + 9, f2[0] - 4, y2 + 9, color=GREEN, width=2.2)
    arrow(draw, f2[0] + f2[2] + 4, y2 + 9, f3[0] - 4, y2 + 9, color=GREEN, width=2.2)
    arrow(draw, fb_x + fb_w + 4, y2 + 9, f4[0] - 4, y2 + 9, color=INK, width=2.2)

    xdu.save_figure(img, out_dir / "fig3_12.png")


# =============================================================================
# 图3.13：线程块内共享内存 SoA 无存储体冲突布局与方位归约（3.3.3）
# =============================================================================
def make_fig3_13(out_dir: Path):
    H_PX = 890
    img, draw, _, _ = xdu.new_canvas(H_PX * 2.54 / 300.0)
    rect(draw, 18, 18, 1618, H_PX - 36, "#FAFBFD", "#B6C6D6", width=1.8, radius=16)

    draw_txt(
        draw, 827, 56,
        "单个线程块 [i]b[/i][sub][i]x[/i][/sub]（负责 [i]D[/i][sub][i]x[/i][/sub] 个连续散射距离格与全部 [i]N[/i][sub]a[/sub] 个活动方位）",
        pt=7.9, color=BLUE, max_w=1500,
    )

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
                    lbl = f"{sym}[{sub_a}][{sub_t}]" if (c_idx < 3 and r_idx < 2) else f"{sym}[·]"
                    draw_txt(draw, cx + cw / 2, ry + rh / 2, lbl, pt=6.8, color=col, max_w=cw - 10)
                cx += cw

        draw_txt(draw, x_left + 50, y_top + mh - 24, "Bank:", pt=6.8, color=GRAY, max_w=88)
        return (x_left + mw / 2, y_top + mh)

    c_re = draw_smem_matrix(74, 94, "实部共享内存 [i]S[/i][sub]re[/sub][[i]N[/i][sub]a[/sub]][[i]D[/i][sub][i]x[/i][/sub]]（SoA，4 B 步长）", "[i]S[/i][sub]re[/sub]", BLUE, BLUE_BG)
    c_im = draw_smem_matrix(896, 94, "虚部共享内存 [i]S[/i][sub]im[/sub][[i]N[/i][sub]a[/sub]][[i]D[/i][sub][i]x[/i][/sub]]（SoA，4 B 步长）", "[i]S[/i][sub]im[/sub]", GREEN, GREEN_BG)

    sync_y = 490
    rect(draw, 74, sync_y, 1506, 66, ORANGE_BG, ORANGE, width=2.0, radius=10)
    draw_txt(
        draw, 827, sync_y + 33,
        "块内栅栏同步（__syncthreads）：确保全部 [i]N[/i][sub]a[/sub] 个方位贡献写入片上共享内存完成",
        pt=7.6, color=ORANGE, max_w=1380,
    )
    arrow(draw, c_re[0], c_re[1] + 4, c_re[0], sync_y - 4, color=BLUE, width=2.2)
    arrow(draw, c_im[0], c_im[1] + 4, c_im[0], sync_y - 4, color=GREEN, width=2.2)

    red_y = 618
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

    out_y = 782
    rect(draw, 374, out_y, 906, 72, BLUE_BG, BLUE, width=2.0, radius=10)
    draw_txt(
        draw, 827, out_y + 36,
        "合并写回全局显存：连续 [i]D[/i][sub][i]x[/i][/sub] 个距离格复散射响应 [i]c[/i][sub][i]i[/i][/sub]([i]m[/i])",
        pt=7.4, color=BLUE, max_w=870,
    )
    arrow(draw, 827, red_y + 112 + 4, 827, out_y - 4, color=BLUE, width=2.2)

    xdu.save_figure(img, out_dir / "fig3_13.png")


# =============================================================================
# 图3.14：双缓冲槽位隔离与双非阻塞流协同架构（3.3.4）
# =============================================================================
def make_fig3_14(out_dir: Path):
    H_PX = 530
    img, draw, _, _ = xdu.new_canvas(H_PX * 2.54 / 300.0)
    rect(draw, 18, 18, 1618, H_PX - 36, "#FAFBFD", "#B6C6D6", width=1.8, radius=16)

    def draw_slot_box(x, y, w, h, title, pulse_lbl, col, bg):
        rect(draw, x, y, w, h, bg, col, width=2.0, radius=10)
        rect(draw, x + 22, y - 18, w - 44, 36, "white", col, width=1.5, radius=6)
        draw_txt(draw, x + w / 2, y, f"{title}（{pulse_lbl}）", pt=7.2, color=col, max_w=w - 56)
        items = [
            "页锁定主机参数区与回波接收区",
            "设备端散射缓冲与卷积输出缓冲",
            "同步事件 [i]E[/i][sub]ready[/sub] / [i]E[/i][sub]done[/sub]",
        ]
        draw_lines(draw, x + w / 2, y + h / 2 + 10, items, pt=7.1, color=INK, line_gap=1.34, max_w=w - 24)

    draw_slot_box(52, 68, 480, 184, "缓冲槽 0", "脉冲 [i]m[/i], [i]m[/i]+2, …", BLUE, BLUE_BG)
    draw_slot_box(52, 304, 480, 184, "缓冲槽 1", "脉冲 [i]m[/i]+1, [i]m[/i]+3, …", GREEN, GREEN_BG)

    s_comp = (682, 64, 520, 148)
    s_copy = (682, 326, 520, 148)
    host_c = (1316, 176, 286, 184)

    rect(draw, *s_comp, "#FFFFFF", GREEN, width=2.1, radius=10)
    draw_lines(draw, s_comp[0] + s_comp[2] / 2, s_comp[1] + s_comp[3] / 2, [
        "计算流 [i]S[/i][sub]comp[/sub]（计算引擎）",
        "参数上传、融合散射与融合卷积",
        "有序更新纹理与分块缓存，记录 [i]E[/i][sub]ready[/sub]",
    ], pt=7.1, color=GREEN, line_gap=1.34, max_w=s_comp[2] - 24)

    rect(draw, *s_copy, "#FFFFFF", ORANGE, width=2.1, radius=10)
    draw_lines(draw, s_copy[0] + s_copy[2] / 2, s_copy[1] + s_copy[3] / 2, [
        "回传流 [i]S[/i][sub]copy[/sub]（DMA 拷贝引擎）",
        "等待 [i]E[/i][sub]ready[/sub] 后异步回传回波",
        "直写页锁定主机区，记录 [i]E[/i][sub]done[/sub]",
    ], pt=7.1, color=ORANGE, line_gap=1.34, max_w=s_copy[2] - 24)

    rect(draw, *host_c, BLUE_BG, BLUE, width=2.0, radius=10)
    draw_lines(draw, host_c[0] + host_c[2] / 2, host_c[1] + host_c[3] / 2, [
        "CPU 主机端处理",
        "同步 [i]E[/i][sub]done[/sub]",
        "合成目标/噪声输出",
        "释放对应槽位复用",
    ], pt=7.1, color=BLUE, line_gap=1.36, max_w=host_c[2] - 22)

    arrow(draw, 536, 138, 678, 138, color=BLUE, width=2.1)
    draw_txt(draw, 607, 114, "槽 0 交替", pt=6.8, color=BLUE, max_w=134)
    polyline_arrow(draw, [(536, 376), (604, 376), (604, 174), (678, 174)], color=GREEN, width=2.1)
    draw_txt(draw, 607, 402, "槽 1 交替", pt=6.8, color=GREEN, max_w=134)

    ev_x = s_comp[0] + s_comp[2] / 2
    arrow(draw, ev_x, s_comp[1] + s_comp[3] + 4, ev_x, s_copy[1] - 4, color=ORANGE, width=2.2)
    rect(draw, ev_x - 246, 246, 492, 46, ORANGE_BG, ORANGE, width=1.5, radius=7)
    draw_txt(draw, ev_x, 269, "设备端流间事件同步（不阻塞主机）", pt=7.0, color=ORANGE, max_w=472)

    polyline_arrow(draw, [(s_copy[0] + s_copy[2] + 4, s_copy[1] + s_copy[3] / 2), (1260, s_copy[1] + s_copy[3] / 2), (1260, host_c[1] + host_c[3] / 2), (host_c[0] - 4, host_c[1] + host_c[3] / 2)], color=BLUE, width=2.2)

    xdu.save_figure(img, out_dir / "fig3_14.png")


# =============================================================================
# 图3.15：同步串行与双流双缓冲异步流水线执行时序对比（3.3.4）
# =============================================================================
def make_fig3_15(out_dir: Path):
    H_PX = 860
    img, draw, _, _ = xdu.new_canvas(H_PX * 2.54 / 300.0)
    rect(draw, 18, 18, 1618, H_PX - 36, "#FAFBFD", "#B6C6D6", width=1.8, radius=16)

    t_x1, t_x2 = 278, 1590
    arrow(draw, t_x1, 56, t_x2, 56, color=INK, width=2.0)
    draw_txt(draw, t_x2 - 54, 36, "时间 [i]t[/i]", pt=7.4, color=INK, max_w=100)

    # 上段：同步串行
    y_seq = 126
    draw_lines(draw, 146, y_seq, ["同步串行", "（无重叠）"], pt=7.6, color=ORANGE, max_w=210)
    sh = 62
    sx = t_x1
    seq_blocks = [
        (216, "计算 [i]m[/i]", GREEN_BG, GREEN),
        (134, "回传 [i]m[/i]", ORANGE_BG, ORANGE),
        (146, "合成 [i]m[/i]", BLUE_BG, BLUE),
        (216, "计算 [i]m[/i]+1", GREEN_BG, GREEN),
        (134, "回传 [i]m[/i]+1", ORANGE_BG, ORANGE),
        (146, "合成 [i]m[/i]+1", BLUE_BG, BLUE),
        (216, "计算 [i]m[/i]+2", GREEN_BG, GREEN),
    ]
    for bw, lbl, bg, ed in seq_blocks:
        rect(draw, sx + 2, y_seq - sh / 2, bw - 4, sh, bg, ed, width=1.7, radius=6)
        draw_txt(draw, sx + bw / 2, y_seq, lbl, pt=6.8, color=ed, max_w=bw - 10)
        sx += bw

    seq_p_w = 216 + 134 + 146
    by_seq = y_seq + 52
    draw.line([pt_xy(t_x1 + 2, by_seq - 10), pt_xy(t_x1 + 2, by_seq), pt_xy(t_x1 + seq_p_w - 2, by_seq), pt_xy(t_x1 + seq_p_w - 2, by_seq - 10)],
              fill=ORANGE, width=round(1.8 * S))
    draw_txt(draw, t_x1 + seq_p_w / 2, by_seq + 20, "串行周期 [i]T[/i][sub]comp[/sub] + [i]T[/i][sub]d2h[/sub] + [i]T[/i][sub]host[/sub]", pt=7.0, color=ORANGE, max_w=seq_p_w + 40)

    xdu.draw_dashed_line(draw, 44 * S, 232 * S, 1608 * S, 232 * S, fill="#C5D2DF", width=2, dash=12, gap=9)

    # 下段：异步双缓冲流水线
    draw_txt(draw, 827, 264, "异步流与双缓冲流水线（双槽乒乓轮换，计算、回传与主机合成交错重叠）", pt=7.5, color=BLUE, max_w=1460)

    lanes = [
        (340, "CPU 提交", INK),
        (464, "计算流 [i]S[/i][sub]comp[/sub]", GREEN),
        (588, "回传流 [i]S[/i][sub]copy[/sub]", ORANGE),
        (712, "CPU 帧合成", BLUE),
    ]
    lh = 62
    for ly, llbl, lcol in lanes:
        draw_txt(draw, 146, ly, llbl, pt=7.5, color=lcol, max_w=218)
        draw.line([pt_xy(t_x1, ly), pt_xy(t_x2, ly)], fill="#DCE4EC", width=round(1.5 * S))

    sub_w = 96
    comp_w = 224
    copy_w = 136
    host_w = 148
    step = 236

    pulses = [
        (0, "[i]m[/i]", "槽0", BLUE, BLUE_BG),
        (1, "[i]m[/i]+1", "槽1", GREEN, GREEN_BG),
        (2, "[i]m[/i]+2", "槽0", BLUE, BLUE_BG),
        (3, "[i]m[/i]+3", "槽1", GREEN, GREEN_BG),
    ]

    ov_x1 = t_x1 + 30 + comp_w + 8
    ov_x2 = t_x1 + 30 + step + comp_w
    rect(draw, ov_x1, lanes[1][0] - lh / 2 - 10, ov_x2 - ov_x1, (lanes[3][0] - lanes[1][0]) + lh + 20, "#F3FAF6", "#C8E6D7", width=1.2, radius=8)
    xdu.draw_dashed_line(draw, ov_x1 * S, (lanes[1][0] - lh / 2 - 12) * S, ov_x1 * S, (lanes[3][0] + lh / 2 + 18) * S, fill=GREEN, width=2, dash=8, gap=6)
    xdu.draw_dashed_line(draw, ov_x2 * S, (lanes[1][0] - lh / 2 - 12) * S, ov_x2 * S, (lanes[3][0] + lh / 2 + 18) * S, fill=GREEN, width=2, dash=8, gap=6)

    for idx, plbl, slbl, col, bg in pulses:
        t_sub = t_x1 + (0 if idx == 0 else (112 if idx == 1 else (idx - 1) * step + 132))
        t_comp = t_x1 + 30 + idx * step
        t_copy = t_comp + comp_w + 8
        t_host = t_copy + copy_w + 10

        if t_sub + sub_w <= t_x2 - 8:
            rect(draw, t_sub, lanes[0][0] - lh / 2 + 6, sub_w, lh - 12, GRAY_BG, col, width=1.6, radius=6)
            draw_txt(draw, t_sub + sub_w / 2, lanes[0][0], f"提 {plbl}", pt=6.4, color=col, max_w=sub_w - 8)
            arrow(draw, t_sub + sub_w / 2, lanes[0][0] + lh / 2 - 5, t_comp + 20, lanes[1][0] - lh / 2 - 2, color=GRAY, width=1.4, head_len=10, head_w=5.5)

        if t_comp + comp_w <= t_x2 - 8:
            rect(draw, t_comp, lanes[1][0] - lh / 2, comp_w, lh, bg, col, width=1.9, radius=7)
            draw_txt(draw, t_comp + comp_w / 2, lanes[1][0], f"计算 {plbl} ({slbl})", pt=6.8, color=col, max_w=comp_w - 14)

        if t_copy + copy_w <= t_x2 - 8:
            rect(draw, t_copy, lanes[2][0] - lh / 2, copy_w, lh, ORANGE_BG, ORANGE, width=1.8, radius=7)
            draw_txt(draw, t_copy + copy_w / 2, lanes[2][0], f"D2H {plbl}", pt=6.8, color=ORANGE, max_w=copy_w - 10)
            arrow(draw, t_comp + comp_w, lanes[1][0] + lh / 2 + 2, t_copy + 6, lanes[2][0] - lh / 2 - 2, color=ORANGE, width=1.8, head_len=11, head_w=6.0)
            if idx == 0:
                draw_txt(draw, t_comp + comp_w + 62, (lanes[1][0] + lanes[2][0]) / 2 - 4, "[i]E[/i][sub]ready[/sub]", pt=6.8, color=ORANGE, max_w=90)

        if t_host + host_w <= t_x2 - 8:
            rect(draw, t_host, lanes[3][0] - lh / 2, host_w, lh, BLUE_BG, BLUE, width=1.8, radius=7)
            draw_txt(draw, t_host + host_w / 2, lanes[3][0], f"合成 {plbl}", pt=6.9, color=BLUE, max_w=host_w - 10)
            arrow(draw, t_copy + copy_w, lanes[2][0] + lh / 2 + 2, t_host + 6, lanes[3][0] - lh / 2 - 2, color=BLUE, width=1.8, head_len=11, head_w=6.0)
            if idx == 0:
                draw_txt(draw, t_copy + copy_w + 56, (lanes[2][0] + lanes[3][0]) / 2 - 4, "[i]E[/i][sub]done[/sub]", pt=6.8, color=BLUE, max_w=90)

    rect(draw, (ov_x1 + ov_x2) / 2 - 186, lanes[3][0] + lh / 2 + 24, 372, 38, "white", GREEN, width=1.4, radius=6)
    draw_txt(draw, (ov_x1 + ov_x2) / 2, lanes[3][0] + lh / 2 + 43, "计算、回传与主机处理重叠", pt=6.8, color=GREEN, max_w=352)

    xdu.save_figure(img, out_dir / "fig3_15.png")


# =============================================================================
# 图3.16：传统流式多次发射与 CUDA Graph 免更新间接发射对比（3.3.5）
# =============================================================================
def make_fig3_16(out_dir: Path):
    H_PX = 620
    img, draw, _, _ = xdu.new_canvas(H_PX * 2.54 / 300.0)
    rect(draw, 18, 18, 1618, H_PX - 36, "#FAFBFD", "#B6C6D6", width=1.8, radius=16)

    # 上半区：传统流式逐脉冲多次 API 发射
    y_s1 = 102
    y_s2 = 212
    draw_lines(draw, 92, 157, ["传统流式", "多次发射"], pt=7.2, color=ORANGE, max_w=134)
    draw_txt(draw, 232, y_s1, "CPU 发射", pt=6.9, color=INK, max_w=146)
    draw_txt(draw, 232, y_s2, "GPU 执行", pt=6.9, color=INK, max_w=146)

    api_steps = [
        (312, 190, "H2D 参数"),
        (524, 198, "散射核发射"),
        (744, 198, "卷积核发射"),
        (964, 190, "事件同步"),
        (1176, 194, "D2H 回传"),
        (1392, 196, "记录完成"),
    ]
    for x, w, lbl in api_steps:
        rect(draw, x, y_s1 - 28, w, 56, ORANGE_BG, ORANGE, width=1.7, radius=7)
        draw_txt(draw, x + w / 2, y_s1, lbl, pt=6.8, color=ORANGE, max_w=w - 12)

    gpu_ops = [
        (338, 154, "拷贝"),
        (556, 212, "融合散射核"),
        (816, 212, "融合卷积核"),
        (1248, 188, "D2H 拷贝"),
    ]
    for x, w, lbl in gpu_ops:
        rect(draw, x, y_s2 - 28, w, 56, BLUE_BG, BLUE, width=1.7, radius=7)
        draw_txt(draw, x + w / 2, y_s2, lbl, pt=6.9, color=BLUE, max_w=w - 12)

    for (ax, aw, _), (gx, gw, _) in zip([api_steps[0], api_steps[1], api_steps[2], api_steps[4]], gpu_ops):
        arrow(draw, ax + aw / 2, y_s1 + 30, gx + 28, y_s2 - 30, color=ORANGE, width=1.5, head_len=10, head_w=5.5)

    draw_lines(draw, 1138, y_s2, ["多次驱动开销", "与执行空隙"], pt=6.7, color=ORANGE, line_gap=1.22, max_w=204)

    xdu.draw_dashed_line(draw, 44 * S, 286 * S, 1608 * S, 286 * S, fill="#C5D2DF", width=2, dash=12, gap=9)

    # 下半区：CUDA Graph 预构建 + 页锁定间接参数块免更新发射
    draw_lines(draw, 92, 448, ["计算图", "间接发射"], pt=7.2, color=GREEN, max_w=134)

    # 左侧初始化一次区
    init_box = (176, 336, 420, 224)
    rect(draw, *init_box, GRAY_BG, PANEL_EDGE, width=1.9, radius=10)
    rect(draw, init_box[0] + 34, init_box[1] - 18, 352, 36, "white", PANEL_EDGE, width=1.4, radius=6)
    draw_txt(draw, init_box[0] + init_box[2] / 2, init_box[1], "初始化阶段（仅 1 次）", pt=6.9, color=PANEL_EDGE, max_w=332)
    draw_lines(draw, init_box[0] + init_box[2] / 2, init_box[1] + 120, [
        "1. 显式构建 7 节点 DAG 拓扑",
        "2. 核函数绑定恒定设备指针",
        "3. 图实例化与 cudaGraphUpload",
    ], pt=6.6, color=INK, line_gap=1.44, max_w=init_box[2] - 20)

    # 右侧运行期逐脉冲免更新复放区
    run_box = (646, 336, 954, 224)
    rect(draw, *run_box, "#F1FBF6", GREEN, width=2.0, radius=10)
    rect(draw, run_box[0] + 178, run_box[1] - 18, 598, 36, "white", GREEN, width=1.5, radius=6)
    draw_txt(draw, run_box[0] + run_box[2] / 2, run_box[1], "运行期逐脉冲复放（免更新图节点参数）", pt=7.0, color=GREEN, max_w=578)

    p_host = (666, 384, 286, 146)
    p_launch = (990, 404, 224, 106)
    p_dev = (1252, 384, 330, 146)

    rect(draw, *p_host, BLUE_BG, BLUE, width=1.8, radius=8)
    draw_lines(draw, p_host[0] + p_host[2] / 2, p_host[1] + p_host[3] / 2, [
        "写入本地页锁定内存",
        "更新参数块 [i]Θ[/i][sub][i]s[/i][/sub]",
        "脉冲号 · 权重 · 分块",
    ], pt=6.6, color=BLUE, line_gap=1.32, max_w=p_host[2] - 14)

    rect(draw, *p_launch, GREEN_BG, GREEN, width=1.9, radius=8)
    draw_lines(draw, p_launch[0] + p_launch[2] / 2, p_launch[1] + p_launch[3] / 2, [
        "单次接口调用",
        "cudaGraphLaunch",
    ], pt=6.7, color=GREEN, line_gap=1.34, max_w=p_launch[2] - 14)

    rect(draw, *p_dev, "#FFFFFF", GREEN, width=1.9, radius=8)
    draw_lines(draw, p_dev[0] + p_dev[2] / 2, p_dev[1] + p_dev[3] / 2, [
        "GPU 硬件按图连续推进",
        "节点 0 拷贝 [i]Θ[/i][sub][i]s[/i][/sub] 至设备端",
        "核函数按恒定地址取参",
    ], pt=6.6, color=INK, line_gap=1.32, max_w=p_dev[2] - 14)

    arrow(draw, init_box[0] + init_box[2] + 4, 448, run_box[0] - 4, 448, color=PANEL_EDGE, width=2.2)
    arrow(draw, p_host[0] + p_host[2] + 4, 457, p_launch[0] - 4, 457, color=BLUE, width=2.0)
    arrow(draw, p_launch[0] + p_launch[2] + 4, 457, p_dev[0] - 4, 457, color=GREEN, width=2.0)

    xdu.save_figure(img, out_dir / "fig3_16.png")


# =============================================================================
# 图3.17：双槽固化计算图拓扑与跨槽事件同步机制（3.3.5）
# =============================================================================
def make_fig3_17(out_dir: Path):
    H_PX = 1320
    img, draw, _, _ = xdu.new_canvas(H_PX * 2.54 / 300.0)
    rect(draw, 18, 18, 1618, H_PX - 36, "#FAFBFD", "#B6C6D6", width=1.8, radius=16)

    top_y = 44
    h_top = 108
    h0 = (56, top_y, 724, h_top)
    h1 = (874, top_y, 724, h_top)

    rect(draw, *h0, BLUE_BG, BLUE, width=2.0, radius=10)
    draw_lines(draw, h0[0] + h0[2] / 2, top_y + h_top / 2, [
        "主机端脉冲 [i]m[/i] 准备（槽位 0，免更新图节点参数）",
        "写页锁定参数块 [i]Θ[/i][sub]0[/sub]（脉冲号、方位权重、分块布局）",
        "发起单次 cudaGraphLaunch（提交固化图 [i]G[/i][sub]0[/sub] 至流 [i]S[/i][sub]0[/sub]）",
    ], pt=7.1, color=BLUE, line_gap=1.28, max_w=h0[2] - 24)

    rect(draw, *h1, GREEN_BG, GREEN, width=2.0, radius=10)
    draw_lines(draw, h1[0] + h1[2] / 2, top_y + h_top / 2, [
        "主机端脉冲 [i]m[/i]+1 准备（槽位 1，免更新图节点参数）",
        "写页锁定参数块 [i]Θ[/i][sub]1[/sub]（脉冲号、方位权重、分块布局）",
        "发起单次 cudaGraphLaunch（提交固化图 [i]G[/i][sub]1[/sub] 至流 [i]S[/i][sub]1[/sub]）",
    ], pt=7.1, color=GREEN, line_gap=1.28, max_w=h1[2] - 24)

    g_y = 216
    g_h = 966
    g0 = (56, g_y, 724, g_h)
    g1 = (874, g_y, 724, g_h)

    rect(draw, *g0, "#FFFFFF", BLUE, width=2.1, radius=14)
    rect(draw, g0[0] + 64, g_y - 20, 596, 40, "white", BLUE, width=1.6, radius=7)
    draw_txt(draw, g0[0] + g0[2] / 2, g_y, "固化计算图 [i]G[/i][sub]0[/sub]（已预上传，槽位流 [i]S[/i][sub]0[/sub]）", pt=7.3, color=BLUE, max_w=572)

    rect(draw, *g1, "#FFFFFF", GREEN, width=2.1, radius=14)
    rect(draw, g1[0] + 64, g_y - 20, 596, 40, "white", GREEN, width=1.6, radius=7)
    draw_txt(draw, g1[0] + g1[2] / 2, g_y, "固化计算图 [i]G[/i][sub]1[/sub]（已预上传，槽位流 [i]S[/i][sub]1[/sub]）", pt=7.3, color=GREEN, max_w=572)

    arrow(draw, h0[0] + h0[2] / 2, top_y + h_top + 3, g0[0] + g0[2] / 2, g_y - 22, color=BLUE, width=2.3)
    arrow(draw, h1[0] + h1[2] / 2, top_y + h_top + 3, g1[0] + g1[2] / 2, g_y - 22, color=GREEN, width=2.3)

    def draw_slot_graph(gx, slot_id, other_id, col, bg):
        if slot_id == "0":
            n0 = (gx + 28, g_y + 54, 314, 94)
            n1 = (gx + 382, g_y + 54, 314, 94)
        else:
            n1 = (gx + 28, g_y + 54, 314, 94)
            n0 = (gx + 382, g_y + 54, 314, 94)

        rect(draw, *n0, bg, col, width=1.8, radius=8)
        draw_lines(draw, n0[0] + n0[2] / 2, n0[1] + n0[3] / 2, [
            "节点 0：H2D 拷贝",
            "拷贝参数块 [i]Θ[/i][sub]" + slot_id + "[/sub]",
        ], pt=7.1, color=col, max_w=n0[2] - 18)

        rect(draw, *n1, ORANGE_BG, ORANGE, width=1.9, radius=8)
        draw_lines(draw, n1[0] + n1[2] / 2, n1[1] + n1[3] / 2, [
            "节点 1：事件等待",
            "等待 [i]E[/i][sub]scat[/sub][sup](" + other_id + ")[/sup]",
        ], pt=7.1, color=ORANGE, max_w=n1[2] - 18)

        n2 = (gx + 34, g_y + 216, 656, 114)
        rect(draw, *n2, bg, col, width=2.1, radius=9)
        draw_lines(draw, n2[0] + n2[2] / 2, n2[1] + n2[3] / 2, [
            "节点 2：融合散射与方位归约核函数",
            "由 [i]Θ[/i][sub]" + slot_id + "[/sub] 间接取参，更新纹理与分块缓存",
            "输出距离向复散射响应至本槽显存缓冲",
        ], pt=7.0, color=INK, line_gap=1.30, max_w=n2[2] - 22)

        arrow(draw, n0[0] + n0[2] / 2, n0[1] + n0[3] + 3, n0[0] + n0[2] / 2, n2[1] - 3, color=col, width=2.0)
        arrow(draw, n1[0] + n1[2] / 2, n1[1] + n1[3] + 3, n1[0] + n1[2] / 2, n2[1] - 3, color=ORANGE, width=2.0)

        if slot_id == "0":
            n4 = (gx + 28, g_y + 416, 376, 108)
            n3 = (gx + 434, g_y + 416, 262, 108)
        else:
            n3 = (gx + 28, g_y + 416, 262, 108)
            n4 = (gx + 320, g_y + 416, 376, 108)

        conc_x = n4[0] - 12
        conc_w = n4[2] + 24
        rect(draw, conc_x, g_y + 398, conc_w, 322, "#F3FAF6", "#9FCBB6", width=1.4, radius=10)

        rect(draw, *n3, ORANGE_BG, ORANGE, width=1.9, radius=8)
        draw_lines(draw, n3[0] + n3[2] / 2, n3[1] + n3[3] / 2, [
            "节点 3：记录事件",
            "触发 [i]E[/i][sub]scat[/sub][sup](" + slot_id + ")[/sup]",
            "解锁对侧散射",
        ], pt=6.9, color=ORANGE, line_gap=1.28, max_w=n3[2] - 16)

        rect(draw, *n4, "#FFFFFF", col, width=2.0, radius=8)
        draw_lines(draw, n4[0] + n4[2] / 2, n4[1] + n4[3] / 2, [
            "节点 4：融合卷积核函数",
            "读取本槽散射与静态表",
            "输出回波 [i]s[/i][sub]c[/sub] 至本槽缓冲",
        ], pt=7.0, color=col, line_gap=1.28, max_w=n4[2] - 18)

        arrow(draw, n4[0] + n4[2] / 2, n2[1] + n2[3] + 3, n4[0] + n4[2] / 2, n4[1] - 3, color=col, width=2.1)
        arrow(draw, n3[0] + n3[2] / 2, n2[1] + n2[3] + 3, n3[0] + n3[2] / 2, n3[1] - 3, color=ORANGE, width=2.1)

        n5 = (n4[0], g_y + 598, n4[2], 104)
        rect(draw, *n5, "#FFFFFF", col, width=2.0, radius=8)
        draw_lines(draw, n5[0] + n5[2] / 2, n5[1] + n5[3] / 2, [
            "节点 5：D2H 异步回传",
            "拷入本槽页锁定主机区",
        ], pt=7.1, color=INK, max_w=n5[2] - 18)
        arrow(draw, n4[0] + n4[2] / 2, n4[1] + n4[3] + 3, n5[0] + n5[2] / 2, n5[1] - 3, color=col, width=2.1)

        note_box = (n3[0], g_y + 604, n3[2], 92)
        rect(draw, *note_box, "#F3FAF6", GREEN, width=1.4, radius=8)
        draw_lines(draw, note_box[0] + note_box[2] / 2, note_box[1] + note_box[3] / 2, [
            "绿色区与对侧",
            "节点 2 并发执行",
        ], pt=6.8, color=GREEN, line_gap=1.28, max_w=note_box[2] - 14)

        n6 = (gx + 54, g_y + 814, 616, 98)
        rect(draw, *n6, GRAY_BG, PANEL_EDGE, width=1.9, radius=8)
        draw_lines(draw, n6[0] + n6[2] / 2, n6[1] + n6[3] / 2, [
            "节点 6：记录事件 [i]E[/i][sub]done[/sub][sup](" + slot_id + ")[/sup]（禁用计时）",
            "供主机同步取回结果并释放槽位 " + slot_id,
        ], pt=7.0, color=INK, max_w=n6[2] - 24)
        arrow(draw, n5[0] + n5[2] / 2, n5[1] + n5[3] + 3, n5[0] + n5[2] / 2, n6[1] - 3, color=PANEL_EDGE, width=2.1)

        return n1, n3

    n1_0, n3_0 = draw_slot_graph(g0[0], "0", "1", BLUE, BLUE_BG)
    n1_1, n3_1 = draw_slot_graph(g1[0], "1", "0", GREEN, GREEN_BG)

    mid_gap = 827
    polyline_arrow(
        draw,
        [
            (n3_0[0] + n3_0[2] + 3, n3_0[1] + n3_0[3] / 2 - 12),
            (mid_gap - 14, n3_0[1] + n3_0[3] / 2 - 12),
            (mid_gap - 14, n1_1[1] + n1_1[3] / 2 - 14),
            (n1_1[0] - 3, n1_1[1] + n1_1[3] / 2 - 14),
        ],
        color=ORANGE, width=2.4, head_len=14, head_w=7.5,
    )

    pts_back = [
        (n3_1[0] - 3, n3_1[1] + n3_1[3] / 2 + 12),
        (mid_gap + 14, n3_1[1] + n3_1[3] / 2 + 12),
        (mid_gap + 14, n1_0[1] + n1_0[3] / 2 + 14),
        (n1_0[0] + n1_0[2] + 3, n1_0[1] + n1_0[3] / 2 + 14),
    ]
    for i in range(len(pts_back) - 2):
        xdu.draw_dashed_line(
            draw, pts_back[i][0] * S, pts_back[i][1] * S,
            pts_back[i + 1][0] * S, pts_back[i + 1][1] * S,
            fill="#C06A2B", width=round(2.0 * S), dash=10, gap=7,
        )
    arrow(draw, pts_back[-2][0], pts_back[-2][1], pts_back[-1][0], pts_back[-1][1],
          color="#C06A2B", width=2.0, head_len=13, head_w=7.0)

    rect(draw, mid_gap - 64, g_y + 270, 128, 122, "#FFF8F0", ORANGE, width=1.6, radius=8)
    draw_lines(draw, mid_gap, g_y + 331, ["跨槽", "事件", "保序"], pt=7.1, color=ORANGE, line_gap=1.28, max_w=114)

    foot_y = H_PX - 102
    rect(draw, 56, foot_y, 1542, 62, GRAY_BG, "#B6C6D6", width=1.6, radius=9)
    draw_txt(
        draw, 827, foot_y + 31,
        "跨槽事件边严保散射状态顺序，释放本槽融合卷积与异步回传同下一脉冲散射计算并发执行",
        pt=7.2, color=INK, max_w=1500,
    )

    xdu.save_figure(img, out_dir / "fig3_17.png")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--out",
        type=Path,
        default=Path(__file__).resolve().parent,
        help="输出目录",
    )
    args = parser.parse_args()
    out_dir = args.out
    out_dir.mkdir(parents=True, exist_ok=True)

    make_fig3_8(out_dir)
    make_fig3_9(out_dir)
    make_fig3_10(out_dir)
    make_fig3_11(out_dir)
    make_fig3_12(out_dir)
    make_fig3_13(out_dir)
    make_fig3_14(out_dir)
    make_fig3_15(out_dir)
    make_fig3_16(out_dir)
    make_fig3_17(out_dir)


if __name__ == "__main__":
    main()
