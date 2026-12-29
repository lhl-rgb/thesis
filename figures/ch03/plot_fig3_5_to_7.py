r"""
第三章 3.2 节正式配图生成脚本（300 DPI，西电五号宋体 + Times New Roman）
输出：
- fig3_5.png：Philox 计数器时空编码与白噪声无状态重建示意
- fig3_6.png：相邻脉冲 FIR 滤波窗口的公共历史输入对应关系
- fig3_7.png：基于无状态计数器的海杂波 GPU 基准并行生成流程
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
GRAY_BG = "#F1F4F8"
PANEL_EDGE = "#5B748A"


def pt_xy(x, y):
    return (round(x * S), round(y * S))


def rect(draw, x, y, w, h, fill, outline=INK, width=2, radius=0):
    box = [pt_xy(x, y), pt_xy(x + w, y + h)]
    w_px = max(1, round(width * S))
    if radius > 0:
        draw.rounded_rectangle(box, radius=round(radius * S), fill=fill, outline=outline, width=w_px)
    else:
        draw.rectangle(box, fill=fill, outline=outline, width=w_px)


def draw_dots(draw, cx, cy, color=INK):
    for dx in (-16, 0, 16):
        draw.ellipse([pt_xy(cx + dx - 3, cy - 3), pt_xy(cx + dx + 3, cy + 3)], fill=color)


def draw_txt(draw, x, y, s, pt=9.5, color=INK, anchor="mm"):
    if s == "⋯":
        draw_dots(draw, x, y, color)
        return
    xdu.draw_rich(draw, x * S, y * S, s, pt=pt, fill=color, anchor=anchor)


def draw_lines(draw, x, y, lines, pt=8.8, color=INK, line_gap=1.28):
    xdu.draw_rich_multiline(draw, x * S, y * S, lines, pt=pt, fill=color, line_gap=line_gap)


def arrow(draw, x1, y1, x2, y2, color=INK, width=2.2):
    xdu.draw_arrow(
        draw, x1 * S, y1 * S, x2 * S, y2 * S,
        fill=color, width=max(2, round(width * S)),
        head_len=15 * S, head_w=8.0 * S,
    )


def polyline_arrow(draw, pts, color=INK, width=2.1):
    w_px = max(2, round(width * S))
    for i in range(len(pts) - 2):
        draw.line([pt_xy(*pts[i]), pt_xy(*pts[i + 1])], fill=color, width=w_px)
    arrow(draw, pts[-2][0], pts[-2][1], pts[-1][0], pts[-1][1], color=color, width=width)


def make_fig3_5():
    """图3.5：128 位 Philox 计数器时空编码与白噪声无状态重建示意"""
    H_PX = 540
    img, draw, _, _ = xdu.new_canvas(H_PX * 2.54 / 300.0)

    draw_txt(draw, 827, 42, "128 位 Philox 计数器时空编码结构", pt=10.5, color=INK)

    fields = [
        (460, "[127:64]", "脉冲时间索引 [i]m[/i] − [i]l[/i]", BLUE, BLUE_BG),
        (155, "[63:56]", "保留位", INK, GRAY_BG),
        (215, "[55:48]", "随机源 [i]s[/i]", ORANGE, ORANGE_BG),
        (290, "[47:32]", "预留通道号", INK, GRAY_BG),
        (240, "[31:16]", "方位号 [i]j[/i]", GREEN, GREEN_BG),
        (240, "[15:0]", "距离号 [i]i[/i]", GREEN, GREEN_BG),
    ]
    x = 27
    for w, bits, val, col, bg in fields:
        rect(draw, x, 86, w, 66, "white", INK, width=1.8)
        draw_txt(draw, x + w / 2, 119, bits, pt=9.5, color=INK)
        rect(draw, x, 152, w, 98, bg, INK, width=1.8)
        draw_txt(draw, x + w / 2, 201, val, pt=9.6, color=col)
        x += w

    y_box = 356
    h_box = 122
    b1_x, b1_w = 27, 276
    b2_x, b2_w = 385, 446
    b3_x, b3_w = 975, 308
    b4_x, b4_w = 1351, 276

    ph_cx = b2_x + b2_w / 2
    arrow(draw, ph_cx, 252, ph_cx, y_box - 2, color=INK, width=2.3)

    rect(draw, b1_x, y_box, b1_w, h_box, BLUE_BG, BLUE, width=2.0, radius=10)
    draw_lines(draw, b1_x + b1_w / 2, y_box + h_box / 2, ["全局种子 [i]η[/i]", "（64 位密钥）"], pt=9.0, color=BLUE)

    rect(draw, b2_x, y_box, b2_w, h_box, "#F5F8FC", INK, width=2.0, radius=10)
    draw_lines(draw, ph_cx, y_box + h_box / 2, ["Philox4×32-10 映射", "10 轮置换与归一化 [i]P[/i][sub][i]η[/i][/sub](·)"], pt=8.7, color=INK)

    rect(draw, b3_x, y_box, b3_w, h_box, "#F5F8FC", BLUE, width=2.0, radius=10)
    draw_lines(draw, b3_x + b3_w / 2, y_box + h_box / 2, ["Box-Muller 变换", "正交分量构造"], pt=8.8, color=BLUE)

    rect(draw, b4_x, y_box, b4_w, h_box, GREEN_BG, GREEN, width=2.0, radius=10)
    draw_lines(draw, b4_x + b4_w / 2, y_box + h_box / 2, ["复高斯白噪声", "[i]w[/i][sub][i]j,i[/i][/sub]([i]m[/i] − [i]l[/i])"], pt=9.0, color=GREEN)

    mid_y = y_box + h_box / 2
    arrow(draw, b1_x + b1_w + 2, mid_y, b2_x - 2, mid_y, color=INK, width=2.2)
    arrow(draw, b2_x + b2_w + 2, mid_y, b3_x - 2, mid_y, color=INK, width=2.2)
    draw_txt(draw, (b2_x + b2_w + b3_x) / 2, mid_y - 34, "([i]U[/i][sub]1[/sub], [i]U[/i][sub]2[/sub])", pt=9.2, color=INK)
    arrow(draw, b3_x + b3_w + 2, mid_y, b4_x - 2, mid_y, color=INK, width=2.2)

    xdu.save_figure(img, HERE / "fig3_5.png")


def make_fig3_6():
    """图3.6：相邻脉冲 FIR 滤波窗口的公共历史输入对应关系"""
    H_PX = 640
    img, draw, _, _ = xdu.new_canvas(H_PX * 2.54 / 300.0)

    centers = (412, 772, 1022, 1236, 1500)
    widths = (340, 340, 114, 240, 250)
    w_args = ("[i]m[/i] − [i]L[/i] + 1", "[i]m[/i] − [i]L[/i] + 2", None, "[i]m[/i]", "[i]m[/i] + 1")
    h_top = ("[i]L[/i] − 1", "[i]L[/i] − 2", None, "0", None)
    h_bot = (None, "[i]L[/i] − 1", None, "1", "0")

    y_top = 112
    y_mid = 322
    y_bot = 532

    x1_pub = centers[1] - widths[1] / 2 - 16
    x2_pub = centers[3] + widths[3] / 2 + 16
    draw.rounded_rectangle(
        [pt_xy(x1_pub, y_mid - 84), pt_xy(x2_pub, y_mid + 84)],
        radius=14 * S, fill="#F1FBF6", outline=GREEN, width=round(1.8 * S),
    )
    rect(draw, (x1_pub + x2_pub) / 2 - 205, y_mid - 110, 410, 44, "white", GREEN, width=1.5, radius=8)
    draw_txt(draw, (x1_pub + x2_pub) / 2, y_mid - 88, "[i]L[/i] − 1 个公共历史样本", pt=8.7, color=GREEN)

    draw_txt(draw, 122, y_top, "[i]y[/i][sub][i]j,i[/i][/sub]([i]m[/i])", pt=10.2, color=BLUE)
    draw_lines(draw, 122, y_mid, ["无状态重建", "白噪声序列"], pt=9.2, color=INK)
    draw_txt(draw, 122, y_bot, "[i]y[/i][sub][i]j,i[/i][/sub]([i]m[/i] + 1)", pt=10.2, color=BLUE)

    for k, (cx, bw) in enumerate(zip(centers, widths)):
        is_common = k in (1, 2, 3)
        bg = GREEN_BG if is_common else ORANGE_BG
        ed = GREEN if is_common else ORANGE
        rect(draw, cx - bw / 2, y_mid - 50, bw, 100, bg, ed, width=1.9, radius=8)
        if w_args[k]:
            draw_txt(draw, cx, y_mid, "[i]w[/i][sub][i]j,i[/i][/sub](" + w_args[k] + ")", pt=9.2, color=ed)
        else:
            draw_dots(draw, cx, y_mid, ed)

        if k != 4:
            rect(draw, cx - bw / 2, y_top - 46, bw, 92, BLUE_BG, BLUE, width=1.8, radius=8)
            if h_top[k]:
                draw_txt(draw, cx, y_top, "[i]h[/i](" + h_top[k] + ")", pt=9.6, color=BLUE)
            else:
                draw_dots(draw, cx, y_top, BLUE)
            if k != 2:
                arrow(draw, cx, y_mid - 52, cx, y_top + 48, color=INK, width=2.0)

        if k != 0:
            rect(draw, cx - bw / 2, y_bot - 46, bw, 92, BLUE_BG, BLUE, width=1.8, radius=8)
            if h_bot[k]:
                draw_txt(draw, cx, y_bot, "[i]h[/i](" + h_bot[k] + ")", pt=9.6, color=BLUE)
            else:
                draw_dots(draw, cx, y_bot, BLUE)
            if k != 2:
                arrow(draw, cx, y_mid + 52, cx, y_bot - 48, color=INK, width=2.0)

    xdu.save_figure(img, HERE / "fig3_6.png")


def make_fig3_7():
    """图3.7：基于无状态计数器的海杂波 GPU 基准并行生成流程"""
    H_PX = 1660
    img, draw, _, _ = xdu.new_canvas(H_PX * 2.54 / 300.0)

    left_x0, right_x0, col_w = 18, 970, 666
    cpu_x = left_x0 + col_w / 2 + 12
    gpu_x = right_x0 + col_w / 2
    mid_x = 827
    lane_bot = H_PX - 16

    def lane(x0, title, edge, hdr_bg):
        draw.rounded_rectangle(
            [pt_xy(x0, 14), pt_xy(x0 + col_w, lane_bot)],
            radius=28 * S, fill="white", outline=edge, width=3 * S,
        )
        draw.rounded_rectangle(
            [pt_xy(x0, 14), pt_xy(x0 + col_w, 100)],
            radius=28 * S, fill=hdr_bg, outline=edge, width=3 * S,
        )
        draw.rectangle([pt_xy(x0 + 2, 68), pt_xy(x0 + col_w - 2, 100)], fill=hdr_bg)
        draw.line([pt_xy(x0, 100), pt_xy(x0 + col_w, 100)], fill=edge, width=3 * S)
        draw_txt(draw, x0 + col_w / 2, 57, title, pt=10.2, color=edge)

    lane(left_x0, "CPU 主机端（Host）", BLUE, BLUE_BG)
    lane(right_x0, "GPU 设备端（Device）", GREEN, GREEN_BG)

    sep_y = 516
    xdu.draw_dashed_line(draw, 32 * S, sep_y * S, 1622 * S, sep_y * S, fill="#9DB1C4", width=2, dash=14, gap=10)
    rect(draw, mid_x - 126, sep_y - 22, 252, 44, "white", "#9DB1C4", width=1.6, radius=8)
    draw_txt(draw, mid_x, sep_y, "逐脉冲实时循环", pt=8.4, color="#4A6075")

    half_cpu = 266
    half_gpu = 282

    def box_stage(cx, cy, lines, half_w, fill="white", edge=PANEL_EDGE, txt_col=INK, h=None, pt=8.2):
        if h is None:
            h = 40 if len(lines) == 1 else (54 if len(lines) == 2 else 74)
        rect(draw, cx - half_w, cy - h, 2 * half_w, 2 * h, fill, edge, width=1.9, radius=8)
        draw_lines(draw, cx, cy, lines, pt=pt, color=txt_col, line_gap=1.28)
        return (cy - h, cy + h)

    def term(cx, cy, label_txt):
        rect(draw, cx - 96, cy - 32, 192, 64, "white", PANEL_EDGE, width=1.9, radius=32)
        draw_txt(draw, cx, cy, label_txt, pt=9.2, color=INK)
        return (cy - 32, cy + 32)

    def vconn(cx, a, b, col=INK):
        arrow(draw, cx, a[1] + 2, cx, b[0] - 2, color=col, width=2.1)

    def xfer(y, lines, forward=True):
        l_x = cpu_x + half_cpu + 3
        r_x = gpu_x - half_gpu - 3
        if forward:
            arrow(draw, l_x, y, r_x, y, color=INK, width=2.2)
        else:
            arrow(draw, r_x, y, l_x, y, color=INK, width=2.2)
        bw = 248
        bh = 28 if len(lines) == 1 else 39
        rect(draw, mid_x - bw / 2, y - bh, bw, 2 * bh, "white", "#6B8296", width=1.7, radius=6)
        draw_lines(draw, mid_x, y, lines, pt=8.0, color=INK, line_gap=1.20)

    b_start = term(cpu_x, 160, "开始")
    b_init_cpu = box_stage(
        cpu_x, 294,
        ["划分 [i]N[/i][sub]az[/sub] × [i]M[/i] 海面散射网格", "预计算 [i]α[/i]([i]j[/i], [i]i[/i])、[i]F[/i][sub]el[/sub]、[i]h[/i]([i]l[/i]) 与 [i]u[/i]([i]n[/i])"],
        half_cpu, fill=BLUE_BG, edge=BLUE, h=54, pt=8.2,
    )
    vconn(cpu_x, b_start, b_init_cpu)

    b_init_gpu = box_stage(
        gpu_x, 294,
        ["分配显存并驻留静态参数", "驻留 [i]α[/i]、[i]F[/i][sub]el[/sub]、[i]u[/i] 及常量内存 [i]h[/i]([i]l[/i])"],
        half_gpu, fill=GREEN_BG, edge=GREEN, h=54, pt=8.1,
    )
    xfer(294, ["静态数据上传", "（H2D）"], forward=True)

    b_map_tbl = box_stage(cpu_x, 434, ["建立散射格—采样点距离映射表"], half_cpu, h=40, pt=8.2)
    vconn(cpu_x, b_init_cpu, b_map_tbl)

    b_az = box_stage(
        cpu_x, 650,
        ["更新波束指向 [i]θ[/i][sub]a[/sub]([i]t[/i][sub][i]m[/i][/sub]) 与受照方位", "计算方位双程权重 [i]F[/i][sub]az[/sub]"],
        half_cpu, h=54, pt=8.2,
    )
    vconn(cpu_x, b_map_tbl, b_az)

    b_k1 = box_stage(
        gpu_x, 650,
        ["核函数 1：散射响应并行计算", "Philox 重建 [i]w[/i][sub][i]j,i[/i][/sub] 与 FIR 慢时间滤波", "分布变换与增益加权，输出 [i]a[/i][sub][i]j,i[/i][/sub]([i]m[/i])"],
        half_gpu, fill=GREEN_BG, edge=GREEN, h=72, pt=8.0,
    )
    xfer(650, ["方位号与 [i]F[/i][sub]az[/sub]", "上传（H2D）"], forward=True)
    vconn(gpu_x, b_init_gpu, b_k1)

    b_k2 = box_stage(
        gpu_x, 854,
        ["核函数 2：沿受照方位相干叠加", "按距离格并行求和，输出 [i]c[/i][sub][i]i[/i][/sub]([i]m[/i])"],
        half_gpu, fill=GREEN_BG, edge=GREEN, h=54, pt=8.1,
    )
    vconn(gpu_x, b_k1, b_k2)

    b_rmap = box_stage(
        cpu_x, 854,
        ["距离映射与复数累加", "形成 [i]N[/i] 点距离冲激响应 [i]h[/i][sub]c[/sub]([i]m[/i], [i]k[/i])"],
        half_cpu, h=54, pt=8.1,
    )
    xfer(854, ["散射响应 [i]c[/i][sub][i]i[/i][/sub]([i]m[/i])", "回传（D2H）"], forward=False)

    b_imp = box_stage(
        cpu_x, 1040,
        ["提交当前脉冲距离冲激响应"],
        half_cpu, h=40, pt=8.2,
    )
    vconn(cpu_x, b_rmap, b_imp)

    b_k3 = box_stage(
        gpu_x, 1040,
        ["核函数 3：快时间波形卷积", "与 [i]u[/i]([i]n[/i]) 卷积输出杂波回波 [i]s[/i][sub]c[/sub]([i]m[/i], [i]k[/i])"],
        half_gpu, fill=GREEN_BG, edge=GREEN, h=54, pt=8.0,
    )
    xfer(1040, ["冲激响应 [i]h[/i][sub]c[/sub]", "上传（H2D）"], forward=True)

    b_gpu_out = box_stage(gpu_x, 1220, ["截取接收窗内 [i]N[/i] 点复基带回波"], half_gpu, h=40, pt=8.2)
    vconn(gpu_x, b_k3, b_gpu_out)

    b_out = box_stage(
        cpu_x, 1220,
        ["接收海杂波复基带回波 [i]s[/i][sub]c[/sub]([i]m[/i], [i]k[/i])", "与目标、热噪声分量合成输出"],
        half_cpu, fill=BLUE_BG, edge=BLUE, h=54, pt=8.1,
    )
    xfer(1220, ["杂波回波 [i]s[/i][sub]c[/sub]", "回传（D2H）"], forward=False)

    yy = 1412
    dw, dh = 178, 64
    pts = [(cpu_x, yy - dh), (cpu_x + dw, yy), (cpu_x, yy + dh), (cpu_x - dw, yy), (cpu_x, yy - dh)]
    draw.polygon([pt_xy(*p) for p in pts[:-1]], fill="white", outline=PANEL_EDGE)
    for i in range(4):
        draw.line([pt_xy(*pts[i]), pt_xy(*pts[i + 1])], fill=PANEL_EDGE, width=round(2.1 * S))
    draw_txt(draw, cpu_x, yy, "仿真结束？", pt=9.0, color=INK)
    vconn(cpu_x, b_out, (yy - dh, yy + dh))

    loop_x = 52
    polyline_arrow(draw, [(cpu_x - dw - 2, yy), (loop_x, yy), (loop_x, 558), (cpu_x, 558)], color=INK, width=2.1)
    draw.ellipse([pt_xy(cpu_x - 5, 553), pt_xy(cpu_x + 5, 563)], fill=INK)
    draw_txt(draw, 112, yy - 28, "否", pt=8.8, color=INK)

    b_free = box_stage(gpu_x, yy, ["释放 GPU 显存与运行资源"], half_gpu, h=40, pt=8.2)
    arrow(draw, cpu_x + dw + 2, yy, gpu_x - half_gpu - 3, yy, color=INK, width=2.1)
    draw_txt(draw, 610, yy - 28, "是", pt=8.8, color=INK)

    b_end = term(gpu_x, 1568, "结束")
    vconn(gpu_x, b_free, b_end)

    xdu.save_figure(img, HERE / "fig3_7.png")


if __name__ == "__main__":
    make_fig3_5()
    make_fig3_6()
    make_fig3_7()
