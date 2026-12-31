r"""
第四章 4.3 节正式配图生成脚本（300 DPI，西电黑白学术框图风格：五号宋体 + Times New Roman）
风格与 fig4_1～fig4_4 完全一致：纯白底、纯黑细线、直角矩形框、虚线分组框、实心三角箭头。
输出：
- fig4_5.png：仿真运行状态转换与实时节拍控制流程图
- fig4_6.png：逐脉冲回波合成引擎双槽预取与多分量合成流程图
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


def dashed(draw, x1, y1, x2, y2, width=1.6, dash=10, gap=8):
    xdu.draw_dashed_line(
        draw, x1 * S, y1 * S, x2 * S, y2 * S,
        fill=BLK, width=max(1, round(width * S)), dash=dash * S, gap=gap * S,
    )


def dashed_rect(draw, x, y, w, h, width=1.7, dash=11, gap=7):
    dashed(draw, x, y, x + w, y, width=width, dash=dash, gap=gap)
    dashed(draw, x + w, y, x + w, y + h, width=width, dash=dash, gap=gap)
    dashed(draw, x + w, y + h, x, y + h, width=width, dash=dash, gap=gap)
    dashed(draw, x, y + h, x, y, width=width, dash=dash, gap=gap)


def diamond(draw, cx, cy, rx, ry, fill=WHT, outline=BLK, width=1.6):
    pts = [pt_xy(cx, cy - ry), pt_xy(cx + rx, cy), pt_xy(cx, cy + ry), pt_xy(cx - rx, cy)]
    draw.polygon(pts, fill=fill, outline=outline)
    draw.line(pts + [pts[0]], fill=outline, width=max(1, round(width * S)))


def draw_txt(draw, x, y, s, pt=8.5, anchor="mm"):
    xdu.draw_rich(draw, x * S, y * S, s, pt=pt, fill=BLK, anchor=anchor)


def draw_box_lines(draw, x, y, w, h, lines, fill=WHT, width=1.6,
                   pt=8.0, line_gap=1.24, pad_x=10, pad_y=6, tag=""):
    rect(draw, x, y, w, h, fill=fill, outline=BLK, width=width)
    check_lines_fit(draw, lines, pt, w - 2 * pad_x, h - 2 * pad_y, line_gap=line_gap, tag=tag)
    xdu.draw_rich_multiline(draw, (x + w / 2) * S, (y + h / 2) * S, lines, pt=pt, fill=BLK, line_gap=line_gap)


def arrow(draw, x1, y1, x2, y2, width=1.7, head_len=12, head_w=6.0):
    xdu.draw_arrow(
        draw, x1 * S, y1 * S, x2 * S, y2 * S,
        fill=BLK, width=max(1, round(width * S)),
        head_len=head_len * S, head_w=head_w * S,
    )


def dashed_arrow(draw, x1, y1, x2, y2, width=1.6, head_len=12, head_w=6.0):
    dx, dy = x2 - x1, y2 - y1
    dist = math.hypot(dx, dy)
    if dist > head_len + 2:
        ux, uy = dx / dist, dy / dist
        dashed(draw, x1, y1, x2 - ux * head_len, y2 - uy * head_len, width=width, dash=9, gap=7)
        arrow(draw, x2 - ux * (head_len + 2), y2 - uy * (head_len + 2), x2, y2,
              width=width, head_len=head_len, head_w=head_w)


def polyline_arrow(draw, pts, width=1.7, head_len=12, head_w=6.0):
    w_px = max(1, round(width * S))
    for i in range(len(pts) - 2):
        draw.line([pt_xy(*pts[i]), pt_xy(*pts[i + 1])], fill=BLK, width=w_px)
    arrow(draw, pts[-2][0], pts[-2][1], pts[-1][0], pts[-1][1], width=width, head_len=head_len, head_w=head_w)


def dashed_polyline_arrow(draw, pts, width=1.6, head_len=12, head_w=6.0):
    for i in range(len(pts) - 2):
        dashed(draw, pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], width=width, dash=9, gap=7)
    dashed_arrow(draw, pts[-2][0], pts[-2][1], pts[-1][0], pts[-1][1], width=width, head_len=head_len, head_w=head_w)


def make_fig4_5():
    """图4.5：仿真运行状态转换与实时节拍控制流程图"""
    H_PX = 1220
    img, draw, _, _ = xdu.new_canvas(H_PX * 2.54 / 300.0)

    # ===== (a) 六态生命周期状态转换（纯中文，宽敞清晰） =====
    draw_txt(draw, 827, 30, "（a）仿真运行六态生命周期状态转换", pt=9.2)

    y_top, h_st = 76, 76
    x_rdy, w_rdy = 96, 224
    x_cfg, w_cfg = 706, 224
    x_run, w_run = 1316, 224

    y_bot = 328
    x_err, w_err = 96, 224
    x_stp, w_stp = 706, 224
    x_pau, w_pau = 1316, 224

    draw_box_lines(draw, x_rdy, y_top, w_rdy, h_st, ["就绪"], width=1.7, pt=8.6, tag="4.5-rdy")
    draw_box_lines(draw, x_cfg, y_top, w_cfg, h_st, ["配置中"], width=1.6, pt=8.6, tag="4.5-cfg")
    draw_box_lines(draw, x_run, y_top, w_run, h_st, ["运行中"], width=1.7, pt=8.6, tag="4.5-run")

    draw_box_lines(draw, x_err, y_bot, w_err, h_st, ["异常"], width=1.6, pt=8.6, tag="4.5-err")
    draw_box_lines(draw, x_stp, y_bot, w_stp, h_st, ["停止中"], width=1.6, pt=8.6, tag="4.5-stp")
    draw_box_lines(draw, x_pau, y_bot, w_pau, h_st, ["暂停"], width=1.6, pt=8.6, tag="4.5-pau")

    # 就绪 <-> 配置中
    arrow(draw, x_rdy + w_rdy + 2, y_top + 22, x_cfg - 2, y_top + 22, width=1.7)
    draw_txt(draw, (x_rdy + w_rdy + x_cfg) / 2, y_top + 2, "提交配置与启动", pt=7.6)
    dashed_arrow(draw, x_cfg - 2, y_top + 54, x_rdy + w_rdy + 2, y_top + 54, width=1.5)
    draw_txt(draw, (x_rdy + w_rdy + x_cfg) / 2, y_top + 76, "校验失败或取消", pt=7.5)

    # 配置中 -> 运行中
    arrow(draw, x_cfg + w_cfg + 2, y_top + 38, x_run - 2, y_top + 38, width=1.7)
    draw_txt(draw, (x_cfg + w_cfg + x_run) / 2, y_top + 16, "流就绪 / 引擎初始化", pt=7.6)

    # 运行中 <-> 暂停（文字置于 y_mid_bus 下方，彻底避开水平线）
    x_dn = x_run + 88
    x_up = x_run + 158
    arrow(draw, x_dn, y_top + h_st + 2, x_dn, y_bot - 2, width=1.7)
    draw_txt(draw, x_dn - 14, 286, "暂停", pt=7.6, anchor="rm")
    arrow(draw, x_up, y_bot - 2, x_up, y_top + h_st + 2, width=1.7)
    draw_txt(draw, x_up + 14, 286, "恢复", pt=7.6, anchor="lm")

    # 暂停 -> 停止中
    arrow(draw, x_pau - 2, y_bot + 38, x_stp + w_stp + 2, y_bot + 38, width=1.7)
    draw_txt(draw, (x_stp + w_stp + x_pau) / 2, y_bot + 16, "停止指令", pt=7.6)

    # 运行中 -> 停止中
    y_mid_bus = 240
    polyline_arrow(draw, [
        (x_run + 24, y_top + h_st + 2),
        (x_run + 24, y_mid_bus),
        (x_stp + 162, y_mid_bus),
        (x_stp + 162, y_bot - 2),
    ], width=1.7)
    draw_txt(draw, (x_stp + 162 + x_run + 24) / 2, y_mid_bus - 20, "停止指令 / 扫完总帧数", pt=7.6)

    # 停止中 -> 就绪
    polyline_arrow(draw, [
        (x_stp + 62, y_bot - 2),
        (x_stp + 62, y_mid_bus),
        (x_rdy + 172, y_mid_bus),
        (x_rdy + 172, y_top + h_st + 2),
    ], width=1.7)
    draw_txt(draw, (x_rdy + 172 + x_stp + 62) / 2, y_mid_bus - 20, "排空尾块并收尾", pt=7.6)

    # 异常 -> 就绪
    x_err_up = x_rdy + 78
    dashed_arrow(draw, x_err_up, y_bot - 2, x_err_up, y_top + h_st + 2, width=1.5)
    draw_txt(draw, x_err_up - 14, (y_top + h_st + y_bot) / 2 - 14, "重新配置", pt=7.4, anchor="rm")
    draw_txt(draw, x_err_up - 14, (y_top + h_st + y_bot) / 2 + 16, "或重连", pt=7.4, anchor="rm")

    # 运行中 -> 异常（外围底部虚线通路，零交叉）
    y_err_bus = 462
    dashed_polyline_arrow(draw, [
        (x_run + w_run + 2, y_top + 38),
        (1602, y_top + 38),
        (1602, y_err_bus),
        (x_err + w_err / 2, y_err_bus),
        (x_err + w_err / 2, y_bot + h_st + 2),
    ], width=1.5)
    draw_txt(draw, 910, y_err_bus - 20, "引擎初始化或逐脉冲计算异常（通知流结束）", pt=7.5)

    # ===== (b) 单调时钟实时节拍与暂停恢复控制流程 =====
    draw_txt(draw, 827, 524, "（b）单调时钟实时节拍与暂停恢复控制流程", pt=9.2)
    dashed_rect(draw, 18, 558, 1618, 638, width=1.6, dash=11, gap=7)

    # 顶行主流程 y = 732（顶部 y=604 留给循环回路）
    ym = 732
    draw_box_lines(draw, 42, ym - 64, 246, 128, ["初始化信号引擎", "记录墙钟基准 [i]w[/i][sub]0[/sub]", "置脉冲号 [i]p[/i] = 0"],
                   width=1.6, pt=7.4, line_gap=1.22, tag="4.5-b1")

    cx_d1 = 446
    diamond(draw, cx_d1, ym, 124, 68, width=1.6)
    xdu.draw_rich_multiline(draw, cx_d1 * S, ym * S, ["暂停或", "停止请求？"], pt=7.0, fill=BLK, line_gap=1.20)

    draw_box_lines(draw, 622, ym - 64, 286, 128, ["计算计划时刻", "等待至脉冲截止点", "滞后时顺序续算"],
                   width=1.6, pt=7.4, line_gap=1.22, tag="4.5-b2")

    draw_box_lines(draw, 956, ym - 64, 286, 128, ["申请空闲槽位", "生成脉冲 [i]p[/i] 回波", "写共享内存/发UDP"],
                   width=1.6, pt=7.3, line_gap=1.22, tag="4.5-b3")

    draw_box_lines(draw, 1290, ym - 64, 294, 128, ["更新运行状态", "统计倍率与滞后", "脉冲号 [i]p[/i] 加 1"],
                   width=1.6, pt=7.4, line_gap=1.22, tag="4.5-b4")

    arrow(draw, 290, ym, cx_d1 - 126, ym, width=1.7)
    arrow(draw, cx_d1 + 126, ym, 620, ym, width=1.7)
    draw_txt(draw, (cx_d1 + 126 + 620) / 2, ym - 22, "否", pt=7.8)
    arrow(draw, 910, ym, 954, ym, width=1.7)
    arrow(draw, 1244, ym, 1288, ym, width=1.7)

    # 底行 y = 1008
    yb = 1008
    draw_box_lines(draw, 42, yb - 64, 252, 128, ["刷新尾块并结束", "通知读端排空", "切换回就绪态"],
                   width=1.6, pt=7.4, line_gap=1.22, tag="4.5-end")

    draw_box_lines(draw, 370, yb - 64, 304, 128, ["发布当前未满块", "阻塞等待恢复/停止", "恢复时重置 [i]w[/i][sub]0[/sub]"],
                   width=1.6, pt=7.4, line_gap=1.22, tag="4.5-pau")

    # d1 -> 暂停处理
    arrow(draw, cx_d1, ym + 70, cx_d1, yb - 66, width=1.7)
    draw_txt(draw, cx_d1 + 16, 868, "暂停", pt=7.6, anchor="lm")

    # 暂停处理 -> 恢复回到节拍等待盒底部
    polyline_arrow(draw, [
        (676, yb),
        (765, yb),
        (765, ym + 66),
    ], width=1.7)
    draw_txt(draw, 720, yb - 22, "恢复", pt=7.6)

    # 暂停处理 -> 停止
    arrow(draw, 368, yb, 296, yb, width=1.6)
    draw_txt(draw, 332, yb - 22, "停止", pt=7.3)

    # d1 直接停止 -> 从菱形左下边竖直降至 y=864（完全在 b1 下方），再左折入收尾盒顶部
    x_stp_tap = cx_d1 - 62   # 384, 位于菱形左下斜边中点 (384, ym + 34 = 766)，远在 b1 (288) 右侧
    y_stp_bus = 864
    polyline_arrow(draw, [
        (x_stp_tap, ym + 34),
        (x_stp_tap, y_stp_bus),
        (168, y_stp_bus),
        (168, yb - 66),
    ], width=1.6)
    draw_txt(draw, 276, y_stp_bus - 20, "停止", pt=7.6)

    # 右下菱形：继续下一脉冲？
    cx_d2 = 1437
    diamond(draw, cx_d2, yb, 152, 72, width=1.6)
    xdu.draw_rich_multiline(draw, cx_d2 * S, yb * S, ["连续模式或", "未达总帧数？"], pt=7.0, fill=BLK, line_gap=1.20)

    arrow(draw, 1437, ym + 66, 1437, yb - 74, width=1.7)

    # d2 "是" -> 右侧经顶部干净回环回到 d1 上方
    y_loop_top = 604
    polyline_arrow(draw, [
        (cx_d2 + 154, yb),
        (1616, yb),
        (1616, y_loop_top),
        (cx_d1, y_loop_top),
        (cx_d1, ym - 70),
    ], width=1.6)
    draw_txt(draw, 1020, y_loop_top - 18, "是（进入下一脉冲循环）", pt=7.6)

    # d2 "否" -> 底部水平回流到收尾盒底部
    y_loop_bot = 1154
    polyline_arrow(draw, [
        (cx_d2, yb + 74),
        (cx_d2, y_loop_bot),
        (168, y_loop_bot),
        (168, yb + 66),
    ], width=1.6)
    draw_txt(draw, 840, y_loop_bot - 20, "否（有限扫描达到总脉冲数，正常结束）", pt=7.6)

    xdu.save_figure(img, HERE / "fig4_5.png")


def make_fig4_6():
    """图4.6：逐脉冲回波合成引擎双槽预取与多分量合成流程图（自顶向下三列并行，宽敞零交叉）"""
    H_PX = 1040
    img, draw, _, _ = xdu.new_canvas(H_PX * 2.54 / 300.0)

    # ===== 顶行：脉冲时序与扫描解算 =====
    draw_box_lines(draw, 227, 32, 1200, 96,
                   ["脉冲时序与机械扫描解算",
                    "全局脉冲号 [i]p[/i]、慢时间 [i]t[/i][sub]p[/sub] = [i]p[/i] / [i]f[/i][sub]r[/sub]、方位角 [i]θ[/i][sub]p[/sub]、扫描圈号与有效扇区判定"],
                   width=1.7, pt=7.8, line_gap=1.28, tag="4.6-in")

    # 顶部分流横线 y = 172（左列入口移至 x1 + 44，避开虚线框标题）
    y_top_bus = 172
    c1, c2, c3 = 294, 827, 1360
    cw = 484
    x1, x2, x3 = c1 - cw / 2, c2 - cw / 2, c3 - cw / 2
    c1_in = x1 + 44
    draw.line([pt_xy(827, 130), pt_xy(827, y_top_bus)], fill=BLK, width=round(1.7 * S))
    draw.line([pt_xy(c1_in, y_top_bus), pt_xy(c3, y_top_bus)], fill=BLK, width=round(1.7 * S))

    # --- 左列：GPU 异步双槽海杂波流水线（虚线分组框） ---
    dashed_rect(draw, x1 - 14, 204, cw + 28, 434, width=1.6, dash=10, gap=6)
    draw_txt(draw, c1_in + 22, 232, "GPU 异步双槽海杂波流水线", pt=7.8, anchor="lm")
    arrow(draw, c1_in, y_top_bus, c1_in, 260, width=1.7)

    draw_box_lines(draw, x1, 262, cw, 118,
                   ["提交第 [i]p[/i] 与 [i]p[/i]+1 脉冲杂波计算",
                    "双槽 CUDA Graph 异步预取"],
                   width=1.6, pt=7.7, line_gap=1.28, tag="4.6-c1")
    arrow(draw, c1, 382, c1, 476, width=1.7)
    draw_txt(draw, c1 + 14, 429, "奇偶槽交替执行", pt=7.4, anchor="lm")

    draw_box_lines(draw, x1, 478, cw, 118,
                   ["读取第 [i]p[/i] 脉冲海杂波结果",
                    "扇区外清零，得海杂波 I/Q"],
                   width=1.6, pt=7.8, line_gap=1.28, tag="4.6-c2")

    # --- 中列：目标回波生成与同脉冲真值 ---
    arrow(draw, c2, y_top_bus, c2, 224, width=1.7)
    draw_box_lines(draw, x2, 226, cw, 102,
                   ["更新 ENU 目标运动状态",
                    "波束调制与距离窗判定"],
                   width=1.6, pt=7.8, line_gap=1.26, tag="4.6-t1")
    arrow(draw, c2, 330, c2, 372, width=1.7)

    draw_box_lines(draw, x2, 374, cw, 102,
                   ["生成目标稀疏冲激响应",
                    "同步记录同脉冲目标真值"],
                   width=1.6, pt=7.8, line_gap=1.26, tag="4.6-t2")
    arrow(draw, c2, 478, c2, 520, width=1.7)

    draw_box_lines(draw, x2, 522, cw, 102,
                   ["发射波形卷积得目标 I/Q",
                    "GPU 直卷 / CPU 稀疏卷积"],
                   width=1.6, pt=7.8, line_gap=1.26, tag="4.6-t3")

    # --- 右列：接收机热噪声 ---
    arrow(draw, c3, y_top_bus, c3, 290, width=1.7)
    draw_box_lines(draw, x3, 292, cw, 118,
                   ["接收机热噪声独立采样",
                    "按 [i]k[/i][sub]B[/sub][i]T[/i][sub]0[/sub][i]B[/i][sub]n[/sub][i]F[/i][sub]n[/sub] 生成复高斯噪声"],
                   width=1.6, pt=7.7, line_gap=1.28, tag="4.6-n1")
    arrow(draw, c3, 412, c3, 476, width=1.7)

    draw_box_lines(draw, x3, 478, cw, 118,
                   ["保持连续热噪声基底",
                    "不受扇区限制，得噪声 I/Q"],
                   width=1.6, pt=7.8, line_gap=1.28, tag="4.6-n2")

    # ===== 汇合横线 y = 690 =====
    y_bot_bus = 690
    draw.line([pt_xy(c1, 598), pt_xy(c1, y_bot_bus)], fill=BLK, width=round(1.7 * S))
    draw.line([pt_xy(c2, 626), pt_xy(c2, y_bot_bus)], fill=BLK, width=round(1.7 * S))
    draw.line([pt_xy(c3, 598), pt_xy(c3, y_bot_bus)], fill=BLK, width=round(1.7 * S))
    draw.line([pt_xy(c1, y_bot_bus), pt_xy(c3, y_bot_bus)], fill=BLK, width=round(1.7 * S))
    draw_txt(draw, c1 + 14, 662, "海杂波 I/Q", pt=7.5, anchor="lm")
    draw_txt(draw, c2 + 14, 662, "目标 I/Q 与真值", pt=7.5, anchor="lm")
    draw_txt(draw, c3 - 14, 662, "热噪声 I/Q", pt=7.5, anchor="rm")
    arrow(draw, 827, y_bot_bus, 827, 728, width=1.8)

    # ===== 倒数第二行：多分量回波相干叠加 =====
    draw_box_lines(draw, 197, 730, 1260, 96,
                   ["多分量回波相干叠加",
                    "合成回波 = 目标 I/Q + 海杂波 I/Q + 热噪声 I/Q（保留各分量回波与目标真值）"],
                   width=1.7, pt=7.7, line_gap=1.28, tag="4.6-sum")

    # ===== 最底行：双路输出 =====
    y_out_bus = 868
    o1, o2 = 436, 1218
    draw.line([pt_xy(827, 828), pt_xy(827, y_out_bus)], fill=BLK, width=round(1.7 * S))
    draw.line([pt_xy(o1, y_out_bus), pt_xy(o2, y_out_bus)], fill=BLK, width=round(1.7 * S))
    arrow(draw, o1, y_out_bus, o1, 906, width=1.7)
    arrow(draw, o2, y_out_bus, o2, 906, width=1.7)

    ow = 696
    draw_box_lines(draw, o1 - ow / 2, 908, ow, 102,
                   ["写入共享内存环形缓冲区",
                    "传递各分量 I/Q 与目标真值至显控界面"],
                   width=1.7, pt=7.7, line_gap=1.26, tag="4.6-o1")
    draw_box_lines(draw, o2 - ow / 2, 908, ow, 102,
                   ["经 UDP 接口发送外部设备",
                    "可选输出原始 I/Q 至外部雷达信号处理机"],
                   width=1.6, pt=7.7, line_gap=1.26, tag="4.6-o2")

    xdu.save_figure(img, HERE / "fig4_6.png")


if __name__ == "__main__":
    make_fig4_5()
    make_fig4_6()
    if OVERFLOWS:
        print("!!! TEXT OVERFLOWS DETECTED !!!")
        for msg in OVERFLOWS:
            print("  ", msg)
        sys.exit(1)
    else:
        print("[OK] All text fits cleanly inside bounding boxes.")
