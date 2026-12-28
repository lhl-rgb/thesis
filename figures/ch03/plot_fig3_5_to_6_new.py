r"""
第三章 3.2 节新版配图生成脚本（300 DPI，西电五号宋体 + Times New Roman）
输出：
- fig3_5_new.png：基于 Philox 计数器的时空索引映射与相邻脉冲 FIR 滤波窗口示意
- fig3_6_new.png：基于无状态计数器的海杂波 GPU 基准并行生成流程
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


def arrow(draw, x1, y1, x2, y2, color=INK, width=2.3):
    xdu.draw_arrow(
        draw, x1 * S, y1 * S, x2 * S, y2 * S,
        fill=color, width=max(2, round(width * S)),
        head_len=15 * S, head_w=8.0 * S,
    )


def polyline_arrow(draw, pts, color=INK, width=2.2):
    w_px = max(2, round(width * S))
    for i in range(len(pts) - 2):
        draw.line([pt_xy(*pts[i]), pt_xy(*pts[i + 1])], fill=color, width=w_px)
    arrow(draw, pts[-2][0], pts[-2][1], pts[-1][0], pts[-1][1], color=color, width=width)


def make_fig3_5():
    H_PX = 1220
    img, draw, _, _ = xdu.new_canvas(H_PX * 2.54 / 300.0)

    # ---------- (a) 128 位 Philox 计数器时空编码与白噪声映射 ----------
    draw_txt(draw, 827, 36, "128 位 Philox 计数器时空编码结构", pt=10.2, color=INK)

    # 总宽 1600 px，左起 x = 27；充足宽度防溢出
    fields = [
        (430, "[127:64]", "脉冲时间索引（64 位）", BLUE, BLUE_BG),
        (160, "[63:56]", "保留位", INK, GRAY_BG),
        (220, "[55:48]", "随机源 [i]s[/i]", ORANGE, ORANGE_BG),
        (330, "[47:32]", "通道号（预留）", INK, GRAY_BG),
        (230, "[31:16]", "方位号 [i]j[/i]", GREEN, GREEN_BG),
        (230, "[15:0]", "距离号 [i]i[/i]", GREEN, GREEN_BG),
    ]
    x = 27
    for w, bits, val, col, bg in fields:
        rect(draw, x, 76, w, 60, "white", INK, width=1.8)
        draw_txt(draw, x + w / 2, 106, bits, pt=9.2, color=INK)
        rect(draw, x, 136, w, 92, bg, INK, width=1.8)
        draw_txt(draw, x + w / 2, 182, val, pt=9.2, color=col)
        x += w

    # 向下接入 Philox 模块
    arrow(draw, 807, 230, 807, 300, color=INK)

    # 下排三模块：密钥 -> Philox -> Box-Muller & 白噪声
    rect(draw, 27, 302, 400, 102, BLUE_BG, BLUE, width=2.0, radius=10)
    draw_lines(draw, 227, 353, ["全局随机种子 [i]η[/i]", "（64 位密钥）"], pt=9.2, color=BLUE)

    rect(draw, 522, 302, 520, 102, "#F5F8FC", INK, width=2.0, radius=10)
    draw_lines(draw, 782, 353, ["Philox4×32-10 无状态映射", "（按时空索引直接求值）"], pt=9.2, color=INK)

    rect(draw, 1137, 302, 490, 102, GREEN_BG, GREEN, width=2.0, radius=10)
    draw_lines(draw, 1382, 353, ["归一化与 Box-Muller 变换", "复高斯白噪声 [i]w[/i][sub][i]j,i[/i][/sub]([i]m[/i] − [i]l[/i])"], pt=9.0, color=GREEN)

    arrow(draw, 429, 353, 520, 353, color=INK)
    arrow(draw, 1044, 353, 1135, 353, color=INK)

    draw_txt(draw, 827, 452, "(a)  计数器时空索引编码与白噪声重建", pt=10.2, color=INK)

    # 浅分割虚线
    xdu.draw_dashed_line(draw, 35 * S, 494 * S, 1619 * S, 494 * S, fill="#C5D2DF", width=2, dash=14, gap=10)

    # ---------- (b) 相邻脉冲 FIR 滤波窗口与公共历史样本 ----------
    off = 532
    centers = (420, 775, 1015, 1205, 1485)
    widths = (340, 340, 112, 200, 270)
    w_args = ("[i]m[/i] − [i]L[/i] + 1", "[i]m[/i] − [i]L[/i] + 2", None, "[i]m[/i]", "[i]m[/i] + 1")
    h_top = ("[i]L[/i] − 1", "[i]L[/i] − 2", None, "0", None)
    h_bot = (None, "[i]L[/i] − 1", None, "1", "0")

    x1_pub = centers[1] - widths[1] / 2 - 16
    x2_pub = centers[3] + widths[3] / 2 + 16
    draw.rounded_rectangle(
        [pt_xy(x1_pub, off + 178), pt_xy(x2_pub, off + 332)],
        radius=12 * S, fill="#F2FBF7", outline=GREEN, width=round(1.6 * S),
    )

    draw_txt(draw, 125, off + 72, "输出 [i]y[/i]([i]m[/i])", pt=9.6, color=BLUE)
    draw_lines(draw, 125, off + 255, ["重建白噪声", "输入序列"], pt=9.2, color=INK)
    draw_txt(draw, 125, off + 445, "输出 [i]y[/i]([i]m[/i] + 1)", pt=9.6, color=BLUE)

    for k, (cx, bw) in enumerate(zip(centers, widths)):
        is_common = k in (1, 2, 3)
        bg = GREEN_BG if is_common else ORANGE_BG
        ed = GREEN if is_common else ORANGE
        rect(draw, cx - bw / 2, off + 206, bw, 98, bg, ed, width=1.9, radius=6)
        if w_args[k]:
            draw_txt(draw, cx, off + 255, "[i]w[/i](" + w_args[k] + ")", pt=9.4, color=ed)
        else:
            draw_dots(draw, cx, off + 255, ed)

        if k != 4:
            rect(draw, cx - bw / 2, off + 26, bw, 90, BLUE_BG, BLUE, width=1.8, radius=6)
            if h_top[k]:
                draw_txt(draw, cx, off + 71, "[i]h[/i](" + h_top[k] + ")", pt=9.4, color=BLUE)
            else:
                draw_dots(draw, cx, off + 71, BLUE)
            if k != 2:
                arrow(draw, cx, off + 204, cx, off + 118, color=INK, width=2.0)

        if k != 0:
            rect(draw, cx - bw / 2, off + 400, bw, 90, BLUE_BG, BLUE, width=1.8, radius=6)
            if h_bot[k]:
                draw_txt(draw, cx, off + 445, "[i]h[/i](" + h_bot[k] + ")", pt=9.4, color=BLUE)
            else:
                draw_dots(draw, cx, off + 445, BLUE)
            if k != 2:
                arrow(draw, cx, off + 306, cx, off + 398, color=INK, width=2.0)

    draw_txt(draw, centers[0], off + 345, "滑出旧样本", pt=8.8, color=ORANGE)
    draw_txt(draw, centers[4], off + 168, "新进入样本", pt=8.8, color=ORANGE)
    draw_txt(draw, 827, off + 538, "注：绿色框内为 [i]L[/i] − 1 个公共历史样本，相邻脉冲按相同索引确定性重建", pt=8.8, color=GREEN)

    draw_txt(draw, 827, 1175, "(b)  相邻脉冲的 FIR 滤波窗口与公共输入对应关系", pt=10.2, color=INK)

    xdu.save_figure(img, HERE / "fig3_5_new.png")


def make_fig3_6():
    H_PX = 1760
    img, draw, _, _ = xdu.new_canvas(H_PX * 2.54 / 300.0)

    # 更宽敞的两栏布局：左栏 [18, 684] (宽666)，右栏 [970, 1636] (宽666)，中间通道宽 286
    left_x0, right_x0, col_w = 18, 970, 666
    cpu_x = left_x0 + col_w / 2 + 12   # 363（左侧留出循环回边空间）
    gpu_x = right_x0 + col_w / 2       # 1303
    mid_x = 827
    lane_bot = 1665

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

    # 阶段分隔虚线
    sep_y = 516
    xdu.draw_dashed_line(draw, 32 * S, sep_y * S, 1622 * S, sep_y * S, fill="#9DB1C4", width=2, dash=14, gap=10)
    rect(draw, mid_x - 126, sep_y - 22, 252, 44, "white", "#9DB1C4", width=1.6, radius=8)
    draw_txt(draw, mid_x, sep_y, "逐脉冲实时循环", pt=8.3, color="#4A6075")

    half_cpu = 266
    half_gpu = 282

    def box_stage(cx, cy, lines, half_w, fill="white", edge=PANEL_EDGE, txt_col=INK, h=None, pt=8.3):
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

    def xfer(y, lines, forward=True, highlight=False):
        l_x = cpu_x + half_cpu + 3
        r_x = gpu_x - half_gpu - 3
        col = ORANGE if highlight else INK
        bg = ORANGE_BG if highlight else "white"
        ed = ORANGE if highlight else "#6B8296"
        if forward:
            arrow(draw, l_x, y, r_x, y, color=col, width=2.2)
        else:
            arrow(draw, r_x, y, l_x, y, color=col, width=2.2)
        bw = 250
        bh = 28 if len(lines) == 1 else 39
        rect(draw, mid_x - bw / 2, y - bh, bw, 2 * bh, bg, ed, width=1.7, radius=6)
        draw_lines(draw, mid_x, y, lines, pt=7.9, color=col, line_gap=1.20)

    # ---- 初始化阶段 ----
    b_start = term(cpu_x, 160, "开始")
    b_init_cpu = box_stage(
        cpu_x, 294,
        ["解析参数并构建散射网格", "计算静态幅度图、FIR 系数与波形"],
        half_cpu, fill=BLUE_BG, edge=BLUE, h=54, pt=8.0,
    )
    vconn(cpu_x, b_start, b_init_cpu)

    b_init_gpu = box_stage(
        gpu_x, 294,
        ["分配显存并驻留静态数据", "驻留幅度图、波形及 FIR 系数"],
        half_gpu, fill=GREEN_BG, edge=GREEN, h=54, pt=8.0,
    )
    xfer(294, ["静态数据上传", "（初始化 H2D）"], forward=True)

    b_map_tbl = box_stage(cpu_x, 434, ["建立散射格—采样点距离映射表"], half_cpu, h=40, pt=8.2)
    vconn(cpu_x, b_init_cpu, b_map_tbl)

    # ---- 逐脉冲实时循环 ----
    b_az = box_stage(
        cpu_x, 650,
        ["更新波束指向与三受照方位", "计算方位双程方向图权重"],
        half_cpu, h=54, pt=8.2,
    )
    vconn(cpu_x, b_map_tbl, b_az)

    b_k1 = box_stage(
        gpu_x, 650,
        ["核函数 1：散射响应并行计算", "Philox 重建白噪声 + FIR 慢时间滤波", "分布变换、纹理调制与双程增益加权"],
        half_gpu, fill=GREEN_BG, edge=GREEN, h=72, pt=8.0,
    )
    xfer(650, ["方位与权重", "上传（H2D）"], forward=True)
    vconn(gpu_x, b_init_gpu, b_k1)

    b_k2 = box_stage(
        gpu_x, 854,
        ["核函数 2：沿方位相干叠加", "按距离格并行求和，输出 [i]M[/i] 点响应"],
        half_gpu, fill=GREEN_BG, edge=GREEN, h=54, pt=8.1,
    )
    vconn(gpu_x, b_k1, b_k2)

    b_rmap = box_stage(
        cpu_x, 854,
        ["距离映射与复数累加", "形成 [i]N[/i] 点离散距离冲激响应"],
        half_cpu, fill=ORANGE_BG, edge=ORANGE, h=54, pt=8.2,
    )
    xfer(854, ["散射响应回传", "（中间 D2H）"], forward=False, highlight=True)

    b_imp = box_stage(
        cpu_x, 1044,
        ["提交当前脉冲距离冲激响应"],
        half_cpu, fill=ORANGE_BG, edge=ORANGE, h=40, pt=8.2,
    )
    vconn(cpu_x, b_rmap, b_imp)

    b_k3 = box_stage(
        gpu_x, 1044,
        ["核函数 3：快时间波形卷积", "与发射波形线性卷积并截取接收窗"],
        half_gpu, fill=GREEN_BG, edge=GREEN, h=54, pt=8.1,
    )
    xfer(1044, ["冲激响应上传", "（中间 H2D）"], forward=True, highlight=True)

    b_gpu_out = box_stage(gpu_x, 1228, ["输出接收窗内 [i]N[/i] 点杂波回波"], half_gpu, h=40, pt=8.2)
    vconn(gpu_x, b_k3, b_gpu_out)

    b_out = box_stage(
        cpu_x, 1228,
        ["接收海杂波复基带回波", "与目标、噪声分量合成输出"],
        half_cpu, fill=BLUE_BG, edge=BLUE, h=54, pt=8.2,
    )
    xfer(1228, ["杂波回波回传", "（最终 D2H）"], forward=False)

    # 判定菱形：仿真结束？
    yy = 1422
    dw, dh = 178, 64
    pts = [(cpu_x, yy - dh), (cpu_x + dw, yy), (cpu_x, yy + dh), (cpu_x - dw, yy), (cpu_x, yy - dh)]
    draw.polygon([pt_xy(*p) for p in pts[:-1]], fill="white", outline=PANEL_EDGE)
    for i in range(4):
        draw.line([pt_xy(*pts[i]), pt_xy(*pts[i + 1])], fill=PANEL_EDGE, width=round(2.1 * S))
    draw_txt(draw, cpu_x, yy, "仿真结束？", pt=9.0, color=INK)
    vconn(cpu_x, b_out, (yy - dh, yy + dh))

    # 循环回边（否）
    loop_x = 52
    polyline_arrow(draw, [(cpu_x - dw - 2, yy), (loop_x, yy), (loop_x, 558), (cpu_x, 558)], color=INK, width=2.1)
    draw.ellipse([pt_xy(cpu_x - 5, 553), pt_xy(cpu_x + 5, 563)], fill=INK)
    draw_txt(draw, 112, yy - 28, "否", pt=8.8, color=INK)

    # 结束分支（是）
    b_free = box_stage(gpu_x, yy, ["释放 GPU 显存与运行资源"], half_gpu, h=40, pt=8.2)
    arrow(draw, cpu_x + dw + 2, yy, gpu_x - half_gpu - 3, yy, color=INK, width=2.1)
    draw_txt(draw, 610, yy - 28, "是", pt=8.8, color=INK)

    b_end = term(gpu_x, 1584, "结束")
    vconn(gpu_x, b_free, b_end)

    # 底部注释图例（位于两栏之外的干净页脚）
    rect(draw, 180, 1702, 36, 24, ORANGE_BG, ORANGE, width=1.6, radius=4)
    draw_txt(draw, 232, 1714, "橙色框与箭头标示基准实现中由 CPU 距离映射引发的跨总线中间数据往返环节", pt=8.4, color=ORANGE, anchor="lm")

    xdu.save_figure(img, HERE / "fig3_6_new.png")


if __name__ == "__main__":
    make_fig3_5()
    make_fig3_6()
