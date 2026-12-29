r"""
第三章 3.3.1 节正式配图生成脚本（300 DPI，西电五号宋体 + Times New Roman）
输出：
- fig3_8.png：设备端数据驻留与有效距离窗融合卷积原理示意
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


def draw_txt(draw, x, y, s, pt=8.5, color=INK, anchor="mm", max_w=None):
    if max_w is not None:
        w = text_width_u(draw, s, pt)
        assert w <= max_w, f"Text overflow: '{s}' width={w:.1f} > max_w={max_w:.1f} at pt={pt}"
    xdu.draw_rich(draw, x * S, y * S, s, pt=pt, fill=color, anchor=anchor)


def draw_lines(draw, x, y, lines, pt=8.0, color=INK, line_gap=1.28, max_w=None):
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


def make_fig3_8():
    """图3.8：设备端数据驻留与有效距离窗融合卷积原理示意（上下双子图）"""
    H_PX = 1480
    img, draw, _, _ = xdu.new_canvas(H_PX * 2.54 / 300.0)

    # =========================================================================
    # 子图 (a)：基准跨总线往返 vs 设备端驻留融合链路
    # =========================================================================
    p1_y, p1_h = 18, 496
    rect(draw, 18, p1_y, 1618, p1_h, "#FAFBFD", "#B6C6D6", width=1.8, radius=16)

    # 上行：基准实现
    y_base = 128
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

    xdu.draw_dashed_line(draw, 44 * S, 218 * S, 1608 * S, 218 * S, fill="#C5D2DF", width=2, dash=12, gap=9)

    # 下行：设备端驻留融合链路
    y_opt = 352
    draw_lines(draw, 84, y_opt, ["优化", "链路"], pt=8.4, color=GREEN, max_w=108)

    gpu_box_x, gpu_box_y, gpu_box_w, gpu_box_h = 146, y_opt - 82, 1064, 166
    rect(draw, gpu_box_x, gpu_box_y, gpu_box_w, gpu_box_h, "#F1FBF6", GREEN, width=2.0, radius=12)
    badge_w = 576
    rect(draw, gpu_box_x + (gpu_box_w - badge_w) / 2, gpu_box_y - 22, badge_w, 42, "white", GREEN, width=1.6, radius=7)
    draw_txt(draw, gpu_box_x + gpu_box_w / 2, gpu_box_y - 1, "GPU 显存驻留（消除中间 PCIe 往返）", pt=7.4, color=GREEN, max_w=badge_w - 20)

    o1 = (170, y_opt - 44, 244, 102)
    o2 = (494, y_opt - 44, 692, 102)
    o3 = (1368, y_opt - 44, 242, 102)

    rect(draw, *o1, GREEN_BG, GREEN, width=1.9, radius=8)
    draw_lines(draw, o1[0] + o1[2] / 2, y_opt + 7, ["GPU 核函数 2", "[i]c[/i][sub][i]i[/i][/sub]([i]m[/i]) 驻留显存"], pt=7.6, color=GREEN, max_w=o1[2] - 20)

    rect(draw, *o2, "#FFFFFF", GREEN, width=2.0, radius=8)
    draw_lines(
        draw, o2[0] + o2[2] / 2, y_opt + 7,
        [
            "有效距离窗融合卷积核函数",
            "按表 [i]P[/i]、[i]r[/i]、[i]b[/i] 跳过零值，直接输出 [i]s[/i][sub]c[/sub]([i]m[/i], [i]k[/i])",
        ],
        pt=7.3, color=INK, line_gap=1.32, max_w=o2[2] - 24,
    )

    rect(draw, *o3, BLUE_BG, BLUE, width=1.9, radius=8)
    draw_lines(draw, o3[0] + o3[2] / 2, y_opt + 7, ["CPU 接收回波", "[i]s[/i][sub]c[/sub]([i]m[/i], [i]k[/i])"], pt=7.6, color=BLUE, max_w=o3[2] - 20)

    arrow(draw, o1[0] + o1[2] + 4, y_opt + 7, o2[0] - 4, y_opt + 7, color=GREEN, width=2.2)
    arrow(draw, gpu_box_x + gpu_box_w + 4, y_opt + 7, o3[0] - 4, y_opt + 7, color=INK, width=2.2)
    draw_txt(draw, (gpu_box_x + gpu_box_w + o3[0]) / 2, y_opt - 20, "D2H 回传", pt=7.2, color=INK, max_w=150)
    draw_txt(draw, (gpu_box_x + gpu_box_w + o3[0]) / 2, y_opt + 34, "仅 1 次", pt=7.2, color=GREEN, max_w=150)

    draw_txt(draw, 827, p1_y + p1_h - 26, "(a) 设备端数据驻留与中间传输消除", pt=8.8, color=INK)

    # =========================================================================
    # 子图 (b)：前缀计数与有效距离窗融合卷积索引机制（N=8, N_tx=3, k=6 算例）
    # =========================================================================
    p2_y, p2_h = 538, 924
    rect(draw, 18, p2_y, 1618, p2_h, "#FAFBFD", "#B6C6D6", width=1.8, radius=16)

    draw_txt(
        draw, 827, p2_y + 38,
        "算例：[i]N[/i] = 8，[i]N[/i][sub]tx[/sub] = 3，有效位置 [i]b[/i] = [0, 2, 5, 7]，计算输出 [i]s[/i][sub]c[/sub]([i]m[/i], 6)",
        pt=7.8, color=BLUE, max_w=1540,
    )

    # 行 1：快时间采样轴 k = 0..7
    x0 = 264
    cw = 166
    y_k = p2_y + 190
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

    # 行 2：前缀计数数组 P[0..8]（9 格）
    y_p = p2_y + 394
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

    # 行 3：左半区驻留压缩索引表（q=0..3），右半区单线程逆序融合乘加框
    y_tbl = p2_y + 686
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

    # 从 P[4]=2 与 P[7]=3 路由折线指向 q=2
    q2_cx = qx0 + 2 * qw + qw / 2
    route_y = p2_y + 522
    polyline_arrow(draw, [(p4_cx, y_p + ph / 2 + 46), (p4_cx, route_y), (q2_cx - 24, route_y), (q2_cx - 24, y_tbl - qh / 2 - 44)], color=ORANGE, width=2.1)
    polyline_arrow(draw, [(p7_cx, y_p + ph / 2 + 46), (p7_cx, route_y), (q2_cx + 24, route_y), (q2_cx + 24, y_tbl - qh / 2 - 44)], color=ORANGE, width=2.1)

    rb_w = 384
    rb_cx = (p4_cx + p7_cx) / 2
    rect(draw, rb_cx - rb_w / 2, route_y - 21, rb_w, 42, "white", ORANGE, width=1.5, radius=7)
    draw_txt(draw, rb_cx, route_y, "[i]O[/i](1) 查表得非零区间 [2, 3)", pt=7.3, color=ORANGE, max_w=rb_w - 20)

    # 右侧融合乘加输出框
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

    draw_txt(draw, 827, p2_y + p2_h - 32, "(b) 基于前缀计数的有效距离窗索引与稀疏融合卷积机制", pt=8.8, color=INK)

    xdu.save_figure(img, HERE / "fig3_8.png")


if __name__ == "__main__":
    make_fig3_8()
