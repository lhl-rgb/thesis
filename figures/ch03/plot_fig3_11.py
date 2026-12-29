r"""
第三章 3.3.4 节正式配图生成脚本（300 DPI，西电五号宋体 + Times New Roman）
输出：
- fig3_11.png：异步流传输与双缓冲流水线架构及执行时序示意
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


def draw_lines(draw, x, y, lines, pt=7.4, color=INK, line_gap=1.28, max_w=None):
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


def make_fig3_11():
    """图3.11：异步流传输与双缓冲流水线架构及执行时序示意"""
    H_PX = 1520
    img, draw, _, _ = xdu.new_canvas(H_PX * 2.54 / 300.0)

    # =========================================================================
    # 子图 (a)：双缓冲槽位隔离与双非阻塞流协同架构
    # =========================================================================
    p1_y, p1_h = 18, 558
    rect(draw, 18, p1_y, 1618, p1_h, "#FAFBFD", "#B6C6D6", width=1.8, radius=16)

    # 左：槽位 0 与槽位 1 两个独立缓冲盒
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

    draw_slot_box(52, 78, 480, 184, "缓冲槽 0", "脉冲 [i]m[/i], [i]m[/i]+2, …", BLUE, BLUE_BG)
    draw_slot_box(52, 314, 480, 184, "缓冲槽 1", "脉冲 [i]m[/i]+1, [i]m[/i]+3, …", GREEN, GREEN_BG)

    # 右：两条独立硬件引擎非阻塞流 + 主机消费
    s_comp = (682, 74, 520, 148)
    s_copy = (682, 336, 520, 148)
    host_c = (1316, 186, 286, 184)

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
        "CPU 主机端消费",
        "同步 [i]E[/i][sub]done[/sub]",
        "合成目标/噪声输出",
        "释放对应槽位复用",
    ], pt=7.1, color=BLUE, line_gap=1.36, max_w=host_c[2] - 22)

    # 连接关系：双槽交替提交至计算流、流间事件同步至回传流、回传完成至主机消费
    arrow(draw, 536, 148, 678, 148, color=BLUE, width=2.1)
    draw_txt(draw, 607, 124, "槽 0 交替", pt=6.8, color=BLUE, max_w=134)
    polyline_arrow(draw, [(536, 386), (604, 386), (604, 184), (678, 184)], color=GREEN, width=2.1)
    draw_txt(draw, 607, 412, "槽 1 交替", pt=6.8, color=GREEN, max_w=134)

    # 流间事件依赖边（竖直箭头 + 徽章）
    ev_x = s_comp[0] + s_comp[2] / 2
    arrow(draw, ev_x, s_comp[1] + s_comp[3] + 4, ev_x, s_copy[1] - 4, color=ORANGE, width=2.2)
    rect(draw, ev_x - 246, 256, 492, 46, ORANGE_BG, ORANGE, width=1.5, radius=7)
    draw_txt(draw, ev_x, 279, "设备端流间事件同步（不阻塞主机）", pt=7.0, color=ORANGE, max_w=472)

    # 回传流 -> 主机消费
    polyline_arrow(draw, [(s_copy[0] + s_copy[2] + 4, s_copy[1] + s_copy[3] / 2), (1260, s_copy[1] + s_copy[3] / 2), (1260, host_c[1] + host_c[3] / 2), (host_c[0] - 4, host_c[1] + host_c[3] / 2)], color=BLUE, width=2.2)

    draw_txt(draw, 827, p1_y + p1_h - 26, "(a) 双缓冲槽位隔离与计算流 / 回传流协同结构", pt=8.8, color=INK)

    # =========================================================================
    # 子图 (b)：同步串行执行 vs 双流双缓冲异步流水线时间轴对比
    # =========================================================================
    p2_y, p2_h = 602, 898
    rect(draw, 18, p2_y, 1618, p2_h, "#FAFBFD", "#B6C6D6", width=1.8, radius=16)

    # 顶部时间轴箭头
    t_x1, t_x2 = 278, 1590
    arrow(draw, t_x1, p2_y + 44, t_x2, p2_y + 44, color=INK, width=2.0)
    draw_txt(draw, t_x2 - 54, p2_y + 24, "时间 [i]t[/i]", pt=7.4, color=INK, max_w=100)

    # --- 上段：同步串行模式 ---
    y_seq = p2_y + 114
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

    # 标出串行单周期宽度
    seq_p_w = 216 + 134 + 146
    by_seq = y_seq + 52
    draw.line([pt_xy(t_x1 + 2, by_seq - 10), pt_xy(t_x1 + 2, by_seq), pt_xy(t_x1 + seq_p_w - 2, by_seq), pt_xy(t_x1 + seq_p_w - 2, by_seq - 10)],
              fill=ORANGE, width=round(1.8 * S))
    draw_txt(draw, t_x1 + seq_p_w / 2, by_seq + 20, "串行周期 [i]T[/i][sub]comp[/sub] + [i]T[/i][sub]d2h[/sub] + [i]T[/i][sub]host[/sub]", pt=7.0, color=ORANGE, max_w=seq_p_w + 40)

    xdu.draw_dashed_line(draw, 44 * S, (p2_y + 218) * S, 1608 * S, (p2_y + 218) * S, fill="#C5D2DF", width=2, dash=12, gap=9)

    # --- 下段：异步双缓冲流水线（4 条泳道） ---
    draw_txt(draw, 827, p2_y + 248, "异步流与双缓冲流水线（双槽乒乓轮换，计算、回传与主机合成交错重叠）", pt=7.5, color=BLUE, max_w=1460)

    lanes = [
        (p2_y + 324, "CPU 提交", INK),
        (p2_y + 448, "计算流 [i]S[/i][sub]comp[/sub]", GREEN),
        (p2_y + 572, "回传流 [i]S[/i][sub]copy[/sub]", ORANGE),
        (p2_y + 696, "CPU 合成消费", BLUE),
    ]
    lh = 62
    for ly, llbl, lcol in lanes:
        draw_txt(draw, 146, ly, llbl, pt=7.5, color=lcol, max_w=218)
        draw.line([pt_xy(t_x1, ly), pt_xy(t_x2, ly)], fill="#DCE4EC", width=round(1.5 * S))

    # 统一时间步（相对比例：提交=96，计算=224，回传=136，消费=148，步距=236）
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

    # 先绘制重叠区间背景辅助虚线，避免遮挡前景任务块文字
    ov_x1 = t_x1 + 30 + comp_w + 8
    ov_x2 = t_x1 + 30 + step + comp_w
    rect(draw, ov_x1, lanes[1][0] - lh / 2 - 10, ov_x2 - ov_x1, (lanes[3][0] - lanes[1][0]) + lh + 20, "#F3FAF6", "#C8E6D7", width=1.2, radius=8)
    xdu.draw_dashed_line(draw, ov_x1 * S, (lanes[1][0] - lh / 2 - 12) * S, ov_x1 * S, (lanes[3][0] + lh / 2 + 18) * S, fill=GREEN, width=2, dash=8, gap=6)
    xdu.draw_dashed_line(draw, ov_x2 * S, (lanes[1][0] - lh / 2 - 12) * S, ov_x2 * S, (lanes[3][0] + lh / 2 + 18) * S, fill=GREEN, width=2, dash=8, gap=6)

    for idx, plbl, slbl, col, bg in pulses:
        # 提交时刻（预取下一个脉冲）
        t_sub = t_x1 + (0 if idx == 0 else (112 if idx == 1 else (idx - 1) * step + 132))
        t_comp = t_x1 + 30 + idx * step
        t_copy = t_comp + comp_w + 8
        t_host = t_copy + copy_w + 10

        # 泳道 0：CPU 提交
        if t_sub + sub_w <= t_x2 - 8:
            rect(draw, t_sub, lanes[0][0] - lh / 2 + 6, sub_w, lh - 12, GRAY_BG, col, width=1.6, radius=6)
            draw_txt(draw, t_sub + sub_w / 2, lanes[0][0], f"提 {plbl}", pt=6.4, color=col, max_w=sub_w - 8)
            arrow(draw, t_sub + sub_w / 2, lanes[0][0] + lh / 2 - 5, t_comp + 20, lanes[1][0] - lh / 2 - 2, color=GRAY, width=1.4, head_len=10, head_w=5.5)

        # 泳道 1：计算流 S_comp
        if t_comp + comp_w <= t_x2 - 8:
            rect(draw, t_comp, lanes[1][0] - lh / 2, comp_w, lh, bg, col, width=1.9, radius=7)
            draw_txt(draw, t_comp + comp_w / 2, lanes[1][0], f"计算 {plbl} ({slbl})", pt=6.8, color=col, max_w=comp_w - 14)

        # 泳道 2：回传流 S_copy + 事件边 E_ready
        if t_copy + copy_w <= t_x2 - 8:
            rect(draw, t_copy, lanes[2][0] - lh / 2, copy_w, lh, ORANGE_BG, ORANGE, width=1.8, radius=7)
            draw_txt(draw, t_copy + copy_w / 2, lanes[2][0], f"D2H {plbl}", pt=6.8, color=ORANGE, max_w=copy_w - 10)
            arrow(draw, t_comp + comp_w, lanes[1][0] + lh / 2 + 2, t_copy + 6, lanes[2][0] - lh / 2 - 2, color=ORANGE, width=1.8, head_len=11, head_w=6.0)
            if idx == 0:
                draw_txt(draw, t_comp + comp_w + 62, (lanes[1][0] + lanes[2][0]) / 2 - 4, "[i]E[/i][sub]ready[/sub]", pt=6.8, color=ORANGE, max_w=90)

        # 泳道 3：CPU 合成消费 + 事件边 E_done
        if t_host + host_w <= t_x2 - 8:
            rect(draw, t_host, lanes[3][0] - lh / 2, host_w, lh, BLUE_BG, BLUE, width=1.8, radius=7)
            draw_txt(draw, t_host + host_w / 2, lanes[3][0], f"合成 {plbl}", pt=6.9, color=BLUE, max_w=host_w - 10)
            arrow(draw, t_copy + copy_w, lanes[2][0] + lh / 2 + 2, t_host + 6, lanes[3][0] - lh / 2 - 2, color=BLUE, width=1.8, head_len=11, head_w=6.0)
            if idx == 0:
                draw_txt(draw, t_copy + copy_w + 56, (lanes[2][0] + lanes[3][0]) / 2 - 4, "[i]E[/i][sub]done[/sub]", pt=6.8, color=BLUE, max_w=90)

    rect(draw, (ov_x1 + ov_x2) / 2 - 186, lanes[3][0] + lh / 2 + 22, 372, 38, "white", GREEN, width=1.4, radius=6)
    draw_txt(draw, (ov_x1 + ov_x2) / 2, lanes[3][0] + lh / 2 + 41, "计算 / 回传 / 消费三向重叠", pt=6.8, color=GREEN, max_w=352)

    draw_txt(draw, 827, p2_y + p2_h - 28, "(b) 同步串行模式与双流双缓冲异步流水线执行时序对比", pt=8.8, color=INK)

    xdu.save_figure(img, HERE / "fig3_11.png")


if __name__ == "__main__":
    make_fig3_11()
