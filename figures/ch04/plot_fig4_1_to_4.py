r"""
第四章 4.1～4.2 节正式配图生成脚本（300 DPI，西电黑白学术框图风格：五号宋体 + Times New Roman）
风格对标项目 docs/figures/architecture/*.svg 与 海杂波计算与并行优化.pdf：
- 纯白底、纯黑细线（1.0～1.4 pt 级别）、直角矩形框、虚线分组框、实心三角箭头；
- 零彩色填充、零圆角装饰、极简凝练中文标注。
输出：
- fig4_1.png：对海监视雷达回波模拟器双进程分层架构图
- fig4_2.png：本地控制帧格式与仿真启动交互时序图
- fig4_3.png：共享内存环形缓冲结构与双信号量同步框图
- fig4_4.png：单脉冲UDP报文封装结构与批量发送流程图
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "common"))
import xdu_plot_style as xdu

S = xdu.SUPERSAMPLE
BLK = "#000000"
WHT = "#FFFFFF"
OVERFLOWS = []


def pt_xy(x, y):
    return (round(x * S), round(y * S))


def measure_rich_logical(draw, text, pt):
    runs = xdu.parse_rich(text, pt)
    return sum(draw.textlength(seg, font=fnt) for seg, fnt, _ in runs) / S


def check_lines_fit(draw, lines, pt, max_w, max_h=None, line_gap=1.24, tag=""):
    for line in lines:
        w = measure_rich_logical(draw, line, pt)
        if w > max_w:
            OVERFLOWS.append(f"[W] {tag}: '{line}' w={w:.1f} > max={max_w:.1f} (pt={pt})")
    if max_h is not None:
        base_h = pt * (xdu.DPI / 72.0)
        tot_h = base_h + max(0, len(lines) - 1) * base_h * line_gap
        if tot_h > max_h:
            OVERFLOWS.append(f"[H] {tag}: {len(lines)} lines h={tot_h:.1f} > max={max_h:.1f} (pt={pt})")


def rect(draw, x, y, w, h, fill=WHT, outline=BLK, width=1.6):
    box = [pt_xy(x, y), pt_xy(x + w, y + h)]
    draw.rectangle(box, fill=fill, outline=outline, width=max(1, round(width * S)))


def dashed_rect(draw, x, y, w, h, width=1.9, dash=12, gap=8):
    dashed(draw, x, y, x + w, y, width=width, dash=dash, gap=gap)
    dashed(draw, x + w, y, x + w, y + h, width=width, dash=dash, gap=gap)
    dashed(draw, x + w, y + h, x, y + h, width=width, dash=dash, gap=gap)
    dashed(draw, x, y + h, x, y, width=width, dash=dash, gap=gap)


def diamond(draw, cx, cy, rx, ry, fill=WHT, outline=BLK, width=1.6):
    pts = [pt_xy(cx, cy - ry), pt_xy(cx + rx, cy), pt_xy(cx, cy + ry), pt_xy(cx - rx, cy)]
    draw.polygon(pts, fill=fill, outline=outline)
    draw.line(pts + [pts[0]], fill=outline, width=max(1, round(width * S)))


def draw_dots(draw, cx, cy):
    for dx in (-14, 0, 14):
        draw.ellipse([pt_xy(cx + dx - 3, cy - 3), pt_xy(cx + dx + 3, cy + 3)], fill=BLK)


def draw_txt(draw, x, y, s, pt=9.5, anchor="mm"):
    if s == "⋯":
        draw_dots(draw, x, y)
        return
    xdu.draw_rich(draw, x * S, y * S, s, pt=pt, fill=BLK, anchor=anchor)


def draw_box_lines(draw, x, y, w, h, lines, fill=WHT, width=1.6,
                   pt=8.8, line_gap=1.24, pad_x=10, pad_y=6, tag=""):
    rect(draw, x, y, w, h, fill=fill, outline=BLK, width=width)
    check_lines_fit(draw, lines, pt, w - 2 * pad_x, h - 2 * pad_y, line_gap=line_gap, tag=tag)
    xdu.draw_rich_multiline(draw, (x + w / 2) * S, (y + h / 2) * S, lines, pt=pt, fill=BLK, line_gap=line_gap)


def arrow(draw, x1, y1, x2, y2, width=1.7, head_len=13, head_w=6.5):
    xdu.draw_arrow(
        draw, x1 * S, y1 * S, x2 * S, y2 * S,
        fill=BLK, width=max(1, round(width * S)),
        head_len=head_len * S, head_w=head_w * S,
    )


def bi_arrow(draw, x1, y1, x2, y2, width=1.7, head_len=12, head_w=6.0):
    draw.line([pt_xy(x1, y1), pt_xy(x2, y2)], fill=BLK, width=max(1, round(width * S)))
    ang = math.atan2(y2 - y1, x2 - x1)
    for (tx, ty, a) in ((x2, y2, ang), (x1, y1, ang + math.pi)):
        hl, hw = head_len * S, head_w * S
        px, py = tx * S, ty * S
        p1 = (px, py)
        p2 = (px - hl * math.cos(a) + hw * math.sin(a), py - hl * math.sin(a) - hw * math.cos(a))
        p3 = (px - hl * math.cos(a) - hw * math.sin(a), py - hl * math.sin(a) + hw * math.cos(a))
        draw.polygon([p1, p2, p3], fill=BLK)


def dashed(draw, x1, y1, x2, y2, width=1.6, dash=10, gap=8):
    xdu.draw_dashed_line(
        draw, x1 * S, y1 * S, x2 * S, y2 * S,
        fill=BLK, width=max(1, round(width * S)), dash=dash * S, gap=gap * S,
    )


def dashed_arrow(draw, x1, y1, x2, y2, width=1.6, head_len=12, head_w=6.0):
    dx, dy = x2 - x1, y2 - y1
    dist = math.hypot(dx, dy)
    if dist > head_len + 2:
        ux, uy = dx / dist, dy / dist
        dashed(draw, x1, y1, x2 - ux * head_len, y2 - uy * head_len, width=width, dash=9, gap=7)
        arrow(draw, x2 - ux * (head_len + 2), y2 - uy * (head_len + 2), x2, y2,
              width=width, head_len=head_len, head_w=head_w)


def polyline_arrow(draw, pts, width=1.7, head_len=13, head_w=6.5):
    w_px = max(1, round(width * S))
    for i in range(len(pts) - 2):
        draw.line([pt_xy(*pts[i]), pt_xy(*pts[i + 1])], fill=BLK, width=w_px)
    arrow(draw, pts[-2][0], pts[-2][1], pts[-1][0], pts[-1][1], width=width, head_len=head_len, head_w=head_w)


def make_fig4_1():
    """图4.1：对海监视雷达回波模拟器双进程分层架构图（标准四层 + 进程边界，纯黑白学术风格，对标王增金图4.1）"""
    H_PX = 960
    img, draw, _, _ = xdu.new_canvas(H_PX * 2.54 / 300.0)

    # 左侧竖向运行边界栏（类似王增金图4.1 用户态/内核态标注）
    bx_l, bw_l = 20, 178
    # 主架构四层横排区域（x=216..1314, w=1098），右侧放外部信号处理机（x=1456..1634, w=178）
    lx, lw = 216, 1098

    # 四个层次的纵向坐标
    y_ui, h_ui = 32, 168      # 第4层：显控界面层（显控进程）
    y_cm, h_cm = 268, 184     # 第3层：通信与数据传输层（进程间与网络边界）
    y_bz, h_bz = 520, 168     # 第2层：仿真业务与控制层（仿真进程）
    y_al, h_al = 756, 168     # 第1层：核心算法与GPU计算层（仿真进程）

    # ===== 左侧进程归属虚线标识 =====
    def draw_side_bracket(y0, h0, lines, tag):
        dashed_rect(draw, bx_l, y0, bw_l, h0, width=1.6, dash=10, gap=6)
        check_lines_fit(draw, lines, 7.6, bw_l - 14, h0 - 14, line_gap=1.30, tag=tag)
        xdu.draw_rich_multiline(draw, (bx_l + bw_l / 2) * S, (y0 + h0 / 2) * S, lines, pt=7.6, fill=BLK, line_gap=1.30)

    draw_side_bracket(y_ui, h_ui, ["显控进程", "（前端）"], "4.1-b1")
    draw_side_bracket(y_cm, h_cm, ["进程间与", "网络边界"], "4.1-b2")
    draw_side_bracket(y_bz, (y_al + h_al) - y_bz, ["仿真进程", "（后端）"], "4.1-b3")

    # ===== 第 4 层：显控界面层 =====
    rect(draw, lx, y_ui, lw, h_ui, fill=WHT, width=1.7)
    draw_txt(draw, lx + lw / 2, y_ui + 34, "显控界面层", pt=9.2)
    ui_w = 248
    ui_gap = 20
    ui_x0 = lx + (lw - (4 * ui_w + 3 * ui_gap)) / 2
    for i, lbl in enumerate(["场景编辑模块", "参数设置模块", "PPI 显示模块", "状态监控模块"]):
        draw_box_lines(draw, ui_x0 + i * (ui_w + ui_gap), y_ui + 68, ui_w, 74, [lbl], width=1.4, pt=7.6, tag=f"4.1-ui{i}")

    # ===== 第 3 层：通信与数据传输层 =====
    rect(draw, lx, y_cm, lw, h_cm, fill=WHT, width=1.7)
    draw_txt(draw, lx + lw / 2, y_cm + 34, "通信与数据传输层", pt=9.2)
    cm_w = 338
    cm_gap = 20
    cm_x0 = lx + (lw - (3 * cm_w + 2 * cm_gap)) / 2
    cm_items = [
        (["本地控制通信模块", "（Unix 域套接字）"], "4.1-cm0"),
        (["共享内存环形缓冲模块", "（POSIX 共享内存）"], "4.1-cm1"),
        (["UDP 数据发送模块", "（非阻塞批量分包）"], "4.1-cm2"),
    ]
    for i, (ls, tag) in enumerate(cm_items):
        draw_box_lines(draw, cm_x0 + i * (cm_w + cm_gap), y_cm + 66, cm_w, 94, ls, width=1.4, pt=7.5, line_gap=1.24, tag=tag)

    # ===== 第 2 层：仿真业务与控制层 =====
    rect(draw, lx, y_bz, lw, h_bz, fill=WHT, width=1.7)
    draw_txt(draw, lx + lw / 2, y_bz + 34, "仿真业务与控制层", pt=9.2)
    bz_w = 338
    bz_gap = 20
    bz_x0 = lx + (lw - (3 * bz_w + 2 * bz_gap)) / 2
    for i, lbl in enumerate(["场景参数配置模块", "仿真运行控制模块", "逐脉冲回波合成模块"]):
        draw_box_lines(draw, bz_x0 + i * (bz_w + bz_gap), y_bz + 68, bz_w, 74, [lbl], width=1.4, pt=7.6, tag=f"4.1-bz{i}")

    # ===== 第 1 层：核心算法与 GPU 计算层 =====
    rect(draw, lx, y_al, lw, h_al, fill=WHT, width=1.7)
    draw_txt(draw, lx + lw / 2, y_al + 34, "核心算法与 GPU 计算层", pt=9.2)
    al_w = 248
    al_gap = 20
    al_x0 = lx + (lw - (4 * al_w + 3 * al_gap)) / 2
    for i, lbl in enumerate(["发射波形与天线", "目标回波生成", "热噪声生成", "海杂波并行生成"]):
        draw_box_lines(draw, al_x0 + i * (al_w + al_gap), y_al + 68, al_w, 74, [lbl], width=1.4, pt=7.6, tag=f"4.1-al{i}")

    # ===== 层间通信与调用箭头 =====
    # 显控界面层 <-> 本地控制通信模块
    cx0 = cm_x0 + cm_w / 2
    bi_arrow(draw, cx0, y_ui + h_ui + 2, cx0, y_cm - 2, width=1.7)
    draw_txt(draw, cx0 + 14, (y_ui + h_ui + y_cm) / 2, "配置、命令与状态", pt=7.5, anchor="lm")

    # 共享内存环形缓冲模块 -> 显控界面层
    cx1 = cm_x0 + cm_w + cm_gap + cm_w / 2
    arrow(draw, cx1, y_cm - 2, cx1, y_ui + h_ui + 2, width=1.8)
    draw_txt(draw, cx1 + 14, (y_ui + h_ui + y_cm) / 2, "完整 I/Q 与目标真值", pt=7.5, anchor="lm")

    # 通信与数据传输层 <-> 仿真业务与控制层（统一标注在箭头右侧，互不重叠）
    bi_arrow(draw, cx0, y_cm + h_cm + 2, cx0, y_bz - 2, width=1.7)
    draw_txt(draw, cx0 + 14, (y_cm + h_cm + y_bz) / 2, "控制与状态交互", pt=7.5, anchor="lm")

    arrow(draw, cx1, y_bz - 2, cx1, y_cm + h_cm + 2, width=1.8)
    draw_txt(draw, cx1 + 14, (y_cm + h_cm + y_bz) / 2, "多分量 I/Q 写入", pt=7.5, anchor="lm")

    cx2 = cm_x0 + 2 * (cm_w + cm_gap) + cm_w / 2
    arrow(draw, cx2, y_bz - 2, cx2, y_cm + h_cm + 2, width=1.8)
    draw_txt(draw, cx2 + 14, (y_cm + h_cm + y_bz) / 2, "原始 I/Q 输出", pt=7.5, anchor="lm")

    # 仿真业务与控制层 <-> 核心算法与 GPU 计算层
    for x_arr in (lx + lw * 0.24, lx + lw * 0.76):
        bi_arrow(draw, x_arr, y_bz + h_bz + 2, x_arr, y_al - 2, width=1.7)
    draw_txt(draw, lx + lw / 2, (y_bz + h_bz + y_al) / 2, "逐脉冲参数调度与回波计算", pt=7.8)

    # ===== 右侧：外部雷达信号处理设备 =====
    ex, ey, ew, eh = 1456, y_cm + 27, 178, 130
    draw_box_lines(draw, ex, ey, ew, eh, ["外部雷达", "信号处理机"], width=1.7, pt=7.5, tag="4.1-ext")
    arrow(draw, lx + lw + 2, ey + eh / 2, ex - 2, ey + eh / 2, width=1.8)
    draw_txt(draw, (lx + lw + ex) / 2, ey + eh / 2 - 26, "UDP", pt=7.6)
    draw_txt(draw, (lx + lw + ex) / 2, ey + eh / 2 + 26, "原始 I/Q", pt=7.3)

    xdu.save_figure(img, HERE / "fig4_1.png")


def make_fig4_2():
    """图4.2：本地控制帧格式与仿真启动交互时序图（纯黑白学术风格，对标 docs/figures/architecture/图4.2）"""
    H_PX = 1140
    img, draw, _, _ = xdu.new_canvas(H_PX * 2.54 / 300.0)

    # ===== (a) 控制帧二进制结构 =====
    draw_txt(draw, 827, 34, "（a）本地控制帧结构", pt=9.2)
    fx, fy, fh = 76, 60, 96
    draw_box_lines(draw, fx, fy, 420, fh, ["4 字节大端长度前缀", "载荷长度 [i]L[/i]（≤ 8 MiB）"], width=1.6, pt=8.0, tag="4.2-hdr")
    draw_box_lines(draw, fx + 420, fy, 1082, fh, ["紧凑 UTF-8 编码 JSON 报文载荷", "包含协议版本、消息类型、请求编号及业务字段"], width=1.6, pt=8.0, tag="4.2-pay")

    # ===== (b) 三泳道启动与传输时序 =====
    draw_txt(draw, 827, 192, "（b）前后端握手、配置、启动与数据传输时序", pt=9.2)

    lanes = [
        (230, "前端显控进程"),
        (827, "后端控制服务"),
        (1424, "仿真运行线程"),
    ]
    top_y = 224
    bot_y = 1108
    for idx, (lx, title) in enumerate(lanes):
        draw_box_lines(draw, lx - 170, top_y, 340, 68, [title], width=1.7, pt=9.0, tag=f"4.2-l{idx}")
        dashed(draw, lx, top_y + 68, lx, bot_y, width=1.5, dash=9, gap=7)

    def seq(y, f, t, text, reply=False, pt=8.2):
        x1, x2 = lanes[f][0], lanes[t][0]
        if reply:
            dashed_arrow(draw, x1, y, x2, y, width=1.6)
        else:
            arrow(draw, x1, y, x2, y, width=1.7)
        cx = (x1 + x2) / 2
        w = measure_rich_logical(draw, text, pt)
        rect(draw, cx - w / 2 - 8, y - 36, w + 16, 28, fill=WHT, outline=WHT, width=0)
        draw_txt(draw, cx, y - 22, text, pt=pt)

    seq(350, 0, 1, "建立本地套接字连接并请求握手", pt=7.9)
    seq(414, 1, 0, "返回握手应答与计算能力清单", reply=True, pt=7.9)
    seq(478, 0, 1, "提交场景配置（未改则复用版本）", pt=7.9)
    seq(542, 1, 0, "返回校验结果与配置版本号", reply=True, pt=7.9)
    seq(606, 0, 1, "按配置版本号请求启动仿真", pt=7.9)

    # 自环：后端创建共享内存
    polyline_arrow(draw, [(827, 606), (924, 606), (924, 668), (829, 668)], width=1.6)
    draw_txt(draw, 944, 637, "创建共享内存与信号量", pt=8.0, anchor="lm")

    seq(716, 1, 0, "返回运行标识及共享内存描述符", reply=True)

    # 自环：前端打开共享内存读端
    polyline_arrow(draw, [(230, 716), (132, 716), (132, 778), (228, 778)], width=1.6)
    draw_txt(draw, 250, 760, "只读打开共享内存并校验头字段", pt=8.0, anchor="lm")

    seq(834, 0, 1, "发送流就绪确认（携带运行标识）")
    seq(894, 1, 2, "摘除路径名并启动逐脉冲生成线程")

    # 自环：运行线程生成回波
    polyline_arrow(draw, [(1424, 894), (1524, 894), (1524, 956), (1426, 956)], width=1.6)
    draw_txt(draw, 1404, 938, "逐脉冲生成回波并写入共享槽位", pt=8.0, anchor="rm")

    # 共享内存发布至前端 + 周期状态推送
    arrow(draw, 1424, 1022, 232, 1022, width=1.8)
    draw_txt(draw, 528, 1000, "读取完整 I/Q 数据块", pt=8.2)
    draw_txt(draw, 1126, 1000, "按块发布回波与目标真值", pt=8.2)

    seq(1086, 1, 0, "周期推送状态，停止时排空结束", reply=True, pt=7.9)

    xdu.save_figure(img, HERE / "fig4_2.png")


def make_fig4_3():
    """图4.3：共享内存环形缓冲结构与双信号量同步框图（纯黑白学术风格，对标 docs/figures/architecture/图4.4）"""
    H_PX = 1140
    img, draw, _, _ = xdu.new_canvas(H_PX * 2.54 / 300.0)

    # ===== (a) 共享内存三级定长二进制布局 =====
    draw_txt(draw, 827, 34, "（a）POSIX 共享内存三级定长布局", pt=9.2)

    y1, h1 = 62, 92
    draw_txt(draw, 104, y1 + h1 / 2, "共享映射区", pt=8.2)
    x = 196
    draw_box_lines(draw, x, y1, 446, h1, ["64 B 全局映射头", "魔数、布局参数与原子状态"], width=1.5, pt=7.8, tag="4.3-mh")
    x += 446
    sw = 240
    for idx, sl in enumerate(["槽位 0", "槽位 1", "⋯", "槽位 [i]C[/i] − 1"]):
        if sl == "⋯":
            rect(draw, x, y1, sw, h1, width=1.5)
            draw_dots(draw, x + sw / 2, y1 + h1 / 2)
        else:
            draw_box_lines(draw, x, y1, sw, h1, [sl, "定长脉冲块"], width=1.7 if idx == 0 else 1.5, pt=7.8, tag=f"4.3-s{idx}")
        if idx == 0:
            s0_x1, s0_x2 = x, x + sw
        x += sw

    y2, h2 = 212, 92
    dashed(draw, s0_x1, y1 + h1, 196, y2, width=1.3, dash=8, gap=6)
    dashed(draw, s0_x2, y1 + h1, 1602, y2, width=1.3, dash=8, gap=6)
    draw_txt(draw, 104, y2 + h2 / 2, "单个槽位", pt=8.2)

    x = 196
    draw_box_lines(draw, x, y2, 266, h2, ["16 B 块头", "序号与有效帧数"], width=1.5, pt=7.8, tag="4.3-bh")
    x += 266
    f0_x1, f0_x2 = x, x + 318
    draw_box_lines(draw, x, y2, 318, h2, ["脉冲帧 0", "定长帧结构"], width=1.7, pt=7.8, tag="4.3-f0")
    x += 318
    draw_box_lines(draw, x, y2, 306, h2, ["脉冲帧 1", "真值与多分量 I/Q"], width=1.5, pt=7.8, tag="4.3-f1")
    x += 306
    rect(draw, x, y2, 150, h2, width=1.5)
    draw_dots(draw, x + 75, y2 + h2 / 2)
    x += 150
    draw_box_lines(draw, x, y2, 366, h2, ["脉冲帧 [i]B[/i] − 1", "块内最多含 [i]B[/i] 脉冲"], width=1.5, pt=7.8, tag="4.3-fn")

    y3, h3 = 362, 128
    dashed(draw, f0_x1, y2 + h2, 196, y3, width=1.3, dash=8, gap=6)
    dashed(draw, f0_x2, y2 + h2, 1602, y3, width=1.3, dash=8, gap=6)
    draw_txt(draw, 104, y3 + h3 / 2, "单脉冲帧", pt=8.2)

    x = 196
    for idx, (pw, ls) in enumerate([
        (234, ["脉冲头", "40 B", "序号/时刻/方位"]),
        (250, ["目标真值", "80[i]K[/i] B", "坐标/速度/照射"]),
        (230, ["目标 I/Q", "[i]N[/i] 点复采样"]),
        (230, ["噪声 I/Q", "[i]N[/i] 点复采样"]),
        (230, ["原始 I/Q", "[i]N[/i] 点复采样"]),
        (232, ["海杂波 I/Q", "可选 [i]N[/i] 点"]),
    ]):
        draw_box_lines(draw, x, y3, pw, h3, ls, width=1.5, pt=7.6, pad_x=6, tag=f"4.3-p{idx}")
        x += pw

    # ===== (b) 三栏双信号量同步框图（精准对标 docs/figures/architecture/图4.4） =====
    draw_txt(draw, 827, 534, "（b）双信号量同步与环形槽位复用机制", pt=9.2)

    by, bh = 566, 544
    # 左：写端
    wx, ww = 38, 434
    dashed_rect(draw, wx, by, ww, bh, width=2.0, dash=12, gap=8)
    draw_txt(draw, wx + ww / 2, by + 34, "仿真进程（写端）", pt=9.2)
    draw_box_lines(draw, wx + 36, by + 78, 362, 78, ["申请空闲槽位"], width=1.5, pt=8.2, tag="4.3-w1")
    draw_box_lines(draw, wx + 36, by + 224, 362, 134, ["写入脉冲头、", "目标真值及", "各路 I/Q 数据"], width=1.5, pt=8.0, tag="4.3-w2")
    draw_box_lines(draw, wx + 36, by + 424, 362, 78, ["发布脉冲数据块"], width=1.5, pt=8.2, tag="4.3-w3")
    arrow(draw, wx + ww / 2, by + 158, wx + ww / 2, by + 222, width=1.6)
    arrow(draw, wx + ww / 2, by + 360, wx + ww / 2, by + 422, width=1.6)

    # 中：共享缓冲与同步
    mx, mw = 616, 422
    dashed_rect(draw, mx, by, mw, bh, width=2.0, dash=12, gap=8)
    draw_txt(draw, mx + mw / 2, by + 34, "共享缓冲与同步", pt=9.2)
    draw_box_lines(draw, mx + 44, by + 78, 334, 78, ["空闲信号量"], width=1.6, pt=8.4, tag="4.3-fr")
    draw_txt(draw, mx + mw / 2, by + 206, "环形缓冲区", pt=8.6)
    rx0, ry0, rw0, rh0 = mx + 44, by + 224, 334, 134
    rect(draw, rx0, ry0, rw0, rh0, width=1.6)
    cw = rw0 / 4.0
    for i in range(4):
        if i > 0:
            draw.line([pt_xy(rx0 + i * cw, ry0), pt_xy(rx0 + i * cw, ry0 + rh0)], fill=BLK, width=round(1.5 * S))
        cx_slot = rx0 + (i + 0.5) * cw
        xdu.draw_rich_multiline(draw, cx_slot * S, (ry0 + rh0 / 2) * S, ["槽", "位", f"{i}"], pt=8.2, fill=BLK, line_gap=1.18)
    draw_box_lines(draw, mx + 44, by + 424, 334, 78, ["就绪信号量"], width=1.6, pt=8.4, tag="4.3-rd")

    # 右：读端
    rx, rw = 1182, 434
    dashed_rect(draw, rx, by, rw, bh, width=2.0, dash=12, gap=8)
    draw_txt(draw, rx + rw / 2, by + 34, "显控进程（读端）", pt=9.2)
    draw_box_lines(draw, rx + 36, by + 78, 362, 78, ["归还已读槽位"], width=1.5, pt=8.2, tag="4.3-r1")
    draw_box_lines(draw, rx + 36, by + 224, 362, 134, ["校验脉冲序号、", "读取各路数据并", "更新 PPI 显示"], width=1.5, pt=8.0, tag="4.3-r2")
    draw_box_lines(draw, rx + 36, by + 424, 362, 78, ["等待就绪槽位"], width=1.5, pt=8.2, tag="4.3-r3")
    arrow(draw, rx + rw / 2, by + 422, rx + rw / 2, by + 360, width=1.6)
    arrow(draw, rx + rw / 2, by + 222, rx + rw / 2, by + 158, width=1.6)

    # 三栏之间的水平同步与数据箭头
    # 顶行：读端 -> 空闲信号量 -> 写端
    arrow(draw, rx + 34, by + 117, mx + 380, by + 117, width=1.7)
    draw_txt(draw, (mx + 380 + rx + 34) / 2, by + 95, "释放", pt=8.2)
    arrow(draw, mx + 42, by + 117, wx + 400, by + 117, width=1.7)
    draw_txt(draw, (wx + 400 + mx + 42) / 2, by + 95, "等待", pt=8.2)

    # 中行：写端 -> 环形缓冲区 -> 读端
    arrow(draw, wx + 400, by + 291, mx + 42, by + 291, width=1.7)
    draw_txt(draw, (wx + 400 + mx + 42) / 2, by + 269, "写入", pt=8.2)
    arrow(draw, mx + 380, by + 291, rx + 34, by + 291, width=1.7)
    draw_txt(draw, (mx + 380 + rx + 34) / 2, by + 269, "读取", pt=8.2)

    # 底行：写端 -> 就绪信号量 -> 读端
    arrow(draw, wx + 400, by + 463, mx + 42, by + 463, width=1.7)
    draw_txt(draw, (wx + 400 + mx + 42) / 2, by + 441, "释放", pt=8.2)
    arrow(draw, mx + 380, by + 463, rx + 34, by + 463, width=1.7)
    draw_txt(draw, (mx + 380 + rx + 34) / 2, by + 441, "等待", pt=8.2)

    xdu.save_figure(img, HERE / "fig4_3.png")


def make_fig4_4():
    """图4.4：单脉冲UDP报文封装结构与批量发送流程图（纯黑白学术风格）"""
    H_PX = 1090
    img, draw, _, _ = xdu.new_canvas(H_PX * 2.54 / 300.0)

    # ===== (a) 单脉冲 UDP 报文封装结构 =====
    draw_txt(draw, 827, 34, "（a）单脉冲 UDP 报文封装结构（小端字节序）", pt=9.2)

    draw_box_lines(draw, 36, 66, 174, 196, ["帧头报 0", "64 B"], width=1.6, pt=8.2, tag="4.4-h0")

    row1 = [
        (206, "0..1 (2 B)", "同步字 7A 7A"),
        (172, "2..3 (2 B)", "帧头长 64"),
        (204, "4..5 (2 B)", "重复周期 PRT"),
        (174, "6 (1 B)", "脉宽 (μs)"),
        (218, "7..8 (2 B)", "采样点数 [i]N[/i]"),
        (218, "9..16 (8 B)", "方位与首距"),
        (194, "17..19 (3 B)", "采样率/模式"),
    ]
    x = 224
    for idx, (w, off, lbl) in enumerate(row1):
        draw_box_lines(draw, x, 66, w, 40, [off], width=1.4, pt=7.1, pad_x=4, pad_y=3, tag=f"4.4-r1o{idx}")
        draw_box_lines(draw, x, 106, w, 50, [lbl], width=1.4, pt=7.5, pad_x=4, pad_y=3, tag=f"4.4-r1v{idx}")
        x += w

    row2 = [
        (332, "20..27 (8 B)", "Unix 毫秒时间戳"),
        (264, "28..35 (8 B)", "平台航向与航速"),
        (188, "36 (1 B)", "圈号 1–255"),
        (232, "37..60 (24 B)", "保留位（清零）"),
        (178, "61 (1 B)", "累加校验"),
        (192, "62..63 (2 B)", "帧尾 C7 C7"),
    ]
    x = 224
    for idx, (w, off, lbl) in enumerate(row2):
        draw_box_lines(draw, x, 172, w, 40, [off], width=1.4, pt=7.1, pad_x=4, pad_y=3, tag=f"4.4-r2o{idx}")
        draw_box_lines(draw, x, 212, w, 50, [lbl], width=1.4, pt=7.5, pad_x=4, pad_y=3, tag=f"4.4-r2v{idx}")
        x += w

    draw_box_lines(draw, 36, 294, 174, 134, ["数据分包", "报 1～[i]M[/i][sub]p[/sub]"], width=1.6, pt=8.2, tag="4.4-p0")

    def draw_pkt(x0, y0, w_seq, w_body, seq_txt, b1, b2, cap, tag):
        draw_box_lines(draw, x0, y0, w_seq, 98, ["1 B", seq_txt], width=1.5, pt=7.5, pad_x=4, tag=tag + "s")
        draw_box_lines(draw, x0 + w_seq, y0, w_body, 98, [b1, b2], width=1.5, pt=7.6, pad_x=6, tag=tag + "b")
        draw_txt(draw, x0 + (w_seq + w_body) / 2, y0 + 122, cap, pt=7.6)

    draw_pkt(224, 294, 110, 304, "包号 1", "前 180 个复样点", "复数 I/Q（1 440 B）", "第 1 包：1 441 B", "4.4-k1")
    draw_dots(draw, 682, 343)
    draw_txt(draw, 682, 416, "免分片满包", pt=7.3)
    draw_pkt(728, 294, 112, 314, "包号 [i]k[/i]", "第 [i]k[/i] 段 180 复样点", "复数 I/Q（1 440 B）", "第 [i]k[/i] 包：1 441 B", "4.4-k2")
    draw_pkt(1182, 294, 118, 310, "包 [i]M[/i][sub]p[/sub]", "剩余复采样点", "按实际余长封装", "尾包长 ≤ 1 441 B", "4.4-k3")

    # ===== (b) 批量非阻塞发送流程（纯黑白标准流程图） =====
    draw_txt(draw, 827, 488, "（b）离散聚集零拷贝装配与非阻塞批量发送流程", pt=9.2)
    dashed_rect(draw, 24, 520, 1606, 544, width=1.6, dash=12, gap=8)

    ym = 668
    draw_box_lines(draw, 54, ym - 68, 332, 136, ["离散聚集装配", "构造帧头与包号数组", "借用回波内存切片"],
                   width=1.6, pt=7.6, line_gap=1.26, tag="4.4-s1")

    draw_box_lines(draw, 444, ym - 68, 338, 136, ["非阻塞批量提交", "单次提交剩余分包", "按发出报数推进偏移"],
                   width=1.6, pt=7.6, line_gap=1.26, tag="4.4-s2")

    diamond(draw, 984, ym, 148, 74, width=1.6)
    xdu.draw_rich_multiline(draw, 984 * S, ym * S, ["本脉冲分包", "全部提交？"], pt=7.3, fill=BLK, line_gap=1.22)

    draw_box_lines(draw, 1200, ym - 60, 398, 120, ["脉冲发送完成", "更新已发脉冲与报数"],
                   width=1.6, pt=7.8, line_gap=1.28, tag="4.4-ok")

    arrow(draw, 388, ym, 442, ym, width=1.7)
    arrow(draw, 784, ym, 834, ym, width=1.7)
    arrow(draw, 1134, ym, 1198, ym, width=1.7)
    draw_txt(draw, 1166, ym - 24, "是", pt=8.2)

    yb = 940
    diamond(draw, 984, yb, 168, 78, width=1.6)
    xdu.draw_rich_multiline(draw, 984 * S, yb * S, ["缓冲暂满且", "未超时限？"], pt=7.3, fill=BLK, line_gap=1.22)

    arrow(draw, 984, ym + 76, 984, yb - 80, width=1.7)
    draw_txt(draw, 1014, (ym + 76 + yb - 80) / 2, "否", pt=8.2)

    draw_box_lines(draw, 434, yb - 60, 326, 120, ["短周期轮询可写", "等待缓冲释放续发"],
                   width=1.6, pt=7.5, line_gap=1.28, tag="4.4-pol")

    arrow(draw, 814, yb, 762, yb, width=1.7)
    draw_txt(draw, 788, yb - 26, "是", pt=8.0)
    arrow(draw, 597, yb - 62, 597, ym + 70, width=1.7)

    draw_box_lines(draw, 1200, yb - 60, 398, 120, ["放弃当前脉冲余包", "记录错误码与放弃数"],
                   width=1.6, pt=7.8, line_gap=1.28, tag="4.4-drp")

    arrow(draw, 1154, yb, 1198, yb, width=1.7)
    draw_txt(draw, 1176, yb - 24, "否", pt=8.2)

    draw_box_lines(draw, 54, yb - 60, 332, 120, ["启动前置校验", "检查地址与兼容参数"],
                   width=1.5, pt=7.6, line_gap=1.28, tag="4.4-pre")
    dashed(draw, 220, ym + 70, 220, yb - 62, width=1.5, dash=8, gap=6)

    xdu.save_figure(img, HERE / "fig4_4.png")


if __name__ == "__main__":
    make_fig4_1()
    make_fig4_2()
    make_fig4_3()
    make_fig4_4()
    if OVERFLOWS:
        print("!!! TEXT OVERFLOWS DETECTED !!!")
        for msg in OVERFLOWS:
            print("  ", msg)
        sys.exit(1)
    else:
        print("[OK] All text fits cleanly inside bounding boxes.")
