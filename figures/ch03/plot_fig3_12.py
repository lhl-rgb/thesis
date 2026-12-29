r"""
第三章 3.3.5 节正式配图生成脚本（300 DPI，西电五号宋体 + Times New Roman）
输出：
- fig3_12.png：基于 CUDA Graph 的双槽固化任务图拓扑与跨槽同步机制示意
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


def draw_lines(draw, x, y, lines, pt=7.3, color=INK, line_gap=1.28, max_w=None):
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


def make_fig3_12():
    """图3.12：基于 CUDA Graph 的双槽固化任务图拓扑与跨槽同步机制示意"""
    H_PX = 1360
    img, draw, _, _ = xdu.new_canvas(H_PX * 2.54 / 300.0)

    # 外框
    rect(draw, 18, 18, 1618, H_PX - 36, "#FAFBFD", "#B6C6D6", width=1.8, radius=16)

    # 顶层：主机端间接参数块写入 + 单次图发射
    top_y = 48
    h_top = 112
    h0 = (56, top_y, 724, h_top)
    h1 = (874, top_y, 724, h_top)

    rect(draw, *h0, BLUE_BG, BLUE, width=2.0, radius=10)
    draw_lines(draw, h0[0] + h0[2] / 2, top_y + h_top / 2, [
        "主机端脉冲 [i]m[/i] 准备（槽位 0，免更新图节点参数）",
        "写页锁定参数块 [i]Θ[/i][sub]0[/sub]（脉冲号、方位权重、分块布局）",
        "发起单次 cudaGraphLaunch（提交固化图 [i]G[/i][sub]0[/sub] 至流 [i]S[/i][sub]0[/sub]）",
    ], pt=7.1, color=BLUE, line_gap=1.30, max_w=h0[2] - 24)

    rect(draw, *h1, GREEN_BG, GREEN, width=2.0, radius=10)
    draw_lines(draw, h1[0] + h1[2] / 2, top_y + h_top / 2, [
        "主机端脉冲 [i]m[/i]+1 准备（槽位 1，免更新图节点参数）",
        "写页锁定参数块 [i]Θ[/i][sub]1[/sub]（脉冲号、方位权重、分块布局）",
        "发起单次 cudaGraphLaunch（提交固化图 [i]G[/i][sub]1[/sub] 至流 [i]S[/i][sub]1[/sub]）",
    ], pt=7.1, color=GREEN, line_gap=1.30, max_w=h1[2] - 24)

    # 两个固化图容器（左右对称）
    g_y = 224
    g_h = 980
    g0 = (56, g_y, 724, g_h)
    g1 = (874, g_y, 724, g_h)

    rect(draw, *g0, "#FFFFFF", BLUE, width=2.1, radius=14)
    rect(draw, g0[0] + 64, g_y - 20, 596, 40, "white", BLUE, width=1.6, radius=7)
    draw_txt(draw, g0[0] + g0[2] / 2, g_y, "固化计算图 [i]G[/i][sub]0[/sub]（已预上传，槽位流 [i]S[/i][sub]0[/sub]）", pt=7.3, color=BLUE, max_w=572)

    rect(draw, *g1, "#FFFFFF", GREEN, width=2.1, radius=14)
    rect(draw, g1[0] + 64, g_y - 20, 596, 40, "white", GREEN, width=1.6, radius=7)
    draw_txt(draw, g1[0] + g1[2] / 2, g_y, "固化计算图 [i]G[/i][sub]1[/sub]（已预上传，槽位流 [i]S[/i][sub]1[/sub]）", pt=7.3, color=GREEN, max_w=572)

    # 顶框向两图的单次发射箭头
    arrow(draw, h0[0] + h0[2] / 2, top_y + h_top + 3, g0[0] + g0[2] / 2, g_y - 22, color=BLUE, width=2.3)
    arrow(draw, h1[0] + h1[2] / 2, top_y + h_top + 3, g1[0] + g1[2] / 2, g_y - 22, color=GREEN, width=2.3)

    # 绘制单个固化图内部 7 个 DAG 节点（槽 0/1 镜像对齐中缝，消除任何连线交叉）
    def draw_slot_graph(gx, slot_id, other_id, col, bg):
        # 两个并行入口节点：靠近中缝放节点 1（Wait 跨槽事件），外侧放节点 0（H2D 参数块）
        if slot_id == "0":
            n0 = (gx + 28, g_y + 58, 314, 96)
            n1 = (gx + 382, g_y + 58, 314, 96)
        else:
            n1 = (gx + 28, g_y + 58, 314, 96)
            n0 = (gx + 382, g_y + 58, 314, 96)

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

        # 节点 2：融合散射核函数（跨槽串行保序区）
        n2 = (gx + 34, g_y + 224, 656, 114)
        rect(draw, *n2, bg, col, width=2.1, radius=9)
        draw_lines(draw, n2[0] + n2[2] / 2, n2[1] + n2[3] / 2, [
            "节点 2：融合散射与方位归约核函数",
            "由 [i]Θ[/i][sub]" + slot_id + "[/sub] 间接取参，更新纹理与分块缓存",
            "输出距离向复散射响应至本槽显存缓冲",
        ], pt=7.0, color=INK, line_gap=1.30, max_w=n2[2] - 22)

        arrow(draw, n0[0] + n0[2] / 2, n0[1] + n0[3] + 3, n0[0] + n0[2] / 2, n2[1] - 3, color=col, width=2.0)
        arrow(draw, n1[0] + n1[2] / 2, n1[1] + n1[3] + 3, n1[0] + n1[2] / 2, n2[1] - 3, color=ORANGE, width=2.0)

        # 节点 3（靠近中缝，记录散射完成事件）与 节点 4（外侧，有效距离窗融合卷积）
        if slot_id == "0":
            n4 = (gx + 28, g_y + 426, 376, 110)
            n3 = (gx + 434, g_y + 426, 262, 110)
        else:
            n3 = (gx + 28, g_y + 426, 262, 110)
            n4 = (gx + 320, g_y + 426, 376, 110)

        # 淡绿底框标出可与对侧节点 2 并发的下游区（节点 4 + 5）
        conc_x = n4[0] - 12
        conc_w = n4[2] + 24
        rect(draw, conc_x, g_y + 408, conc_w, 326, "#F3FAF6", "#9FCBB6", width=1.4, radius=10)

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

        # 节点 2 竖直分叉至 节点 3 和 节点 4（无斜线交叉）
        arrow(draw, n4[0] + n4[2] / 2, n2[1] + n2[3] + 3, n4[0] + n4[2] / 2, n4[1] - 3, color=col, width=2.1)
        arrow(draw, n3[0] + n3[2] / 2, n2[1] + n2[3] + 3, n3[0] + n3[2] / 2, n3[1] - 3, color=ORANGE, width=2.1)

        # 节点 5：D2H 回传本槽回波
        n5 = (n4[0], g_y + 610, n4[2], 106)
        rect(draw, *n5, "#FFFFFF", col, width=2.0, radius=8)
        draw_lines(draw, n5[0] + n5[2] / 2, n5[1] + n5[3] / 2, [
            "节点 5：D2H 异步回传",
            "拷入本槽页锁定主机区",
        ], pt=7.1, color=INK, max_w=n5[2] - 18)
        arrow(draw, n4[0] + n4[2] / 2, n4[1] + n4[3] + 3, n5[0] + n5[2] / 2, n5[1] - 3, color=col, width=2.1)

        # 并发区注记框放在节点 3 正下方空白区，用小细箭头指向淡绿并发区，彻底避免与竖直箭头交叉
        note_box = (n3[0], g_y + 616, n3[2], 94)
        rect(draw, *note_box, "#F3FAF6", GREEN, width=1.4, radius=8)
        draw_lines(draw, note_box[0] + note_box[2] / 2, note_box[1] + note_box[3] / 2, [
            "绿色区与对侧",
            "节点 2 并发执行",
        ], pt=6.8, color=GREEN, line_gap=1.28, max_w=note_box[2] - 14)

        # 节点 6：记录回传完成事件 E_done（竖直箭头直连节点 5，无遮挡）
        n6 = (gx + 54, g_y + 826, 616, 98)
        rect(draw, *n6, GRAY_BG, PANEL_EDGE, width=1.9, radius=8)
        draw_lines(draw, n6[0] + n6[2] / 2, n6[1] + n6[3] / 2, [
            "节点 6：记录事件 [i]E[/i][sub]done[/sub][sup](" + slot_id + ")[/sup]（禁用计时）",
            "供主机同步取回结果并释放槽位 " + slot_id,
        ], pt=7.0, color=INK, max_w=n6[2] - 24)
        arrow(draw, n5[0] + n5[2] / 2, n5[1] + n5[3] + 3, n5[0] + n5[2] / 2, n6[1] - 3, color=PANEL_EDGE, width=2.1)

        return n1, n3

    n1_0, n3_0 = draw_slot_graph(g0[0], "0", "1", BLUE, BLUE_BG)
    n1_1, n3_1 = draw_slot_graph(g1[0], "1", "0", GREEN, GREEN_BG)

    # 跨槽事件同步边：槽 0 节点 3 ---> 中缝上行 ---> 槽 1 节点 1（零交叉！）
    mid_gap = 827
    polyline_arrow(
        draw,
        [
            (n3_0[0] + n3_0[2] + 3, n3_0[1] + n3_0[3] / 2 - 10),
            (mid_gap - 14, n3_0[1] + n3_0[3] / 2 - 10),
            (mid_gap - 14, n1_1[1] + n1_1[3] / 2),
            (n1_1[0] - 3, n1_1[1] + n1_1[3] / 2),
        ],
        color=ORANGE, width=2.4, head_len=14, head_w=7.5,
    )

    # 跨槽事件同步边（虚线反馈，下一周期）：槽 1 节点 3 ---> 中缝上行 ---> 槽 0 节点 1（零交叉！）
    pts_back = [
        (n3_1[0] - 3, n3_1[1] + n3_1[3] / 2 + 12),
        (mid_gap + 14, n3_1[1] + n3_1[3] / 2 + 12),
        (mid_gap + 14, n1_0[1] + n1_0[3] / 2),
        (n1_0[0] + n1_0[2] + 3, n1_0[1] + n1_0[3] / 2),
    ]
    for i in range(len(pts_back) - 2):
        xdu.draw_dashed_line(
            draw, pts_back[i][0] * S, pts_back[i][1] * S,
            pts_back[i + 1][0] * S, pts_back[i + 1][1] * S,
            fill="#C06A2B", width=round(2.0 * S), dash=10, gap=7,
        )
    arrow(draw, pts_back[-2][0], pts_back[-2][1], pts_back[-1][0], pts_back[-1][1],
          color="#C06A2B", width=2.0, head_len=13, head_w=7.0)

    # 中缝徽章：跨槽事件保序
    rect(draw, mid_gap - 64, g_y + 278, 128, 122, "#FFF8F0", ORANGE, width=1.6, radius=8)
    draw_lines(draw, mid_gap, g_y + 339, ["跨槽", "事件", "保序"], pt=7.1, color=ORANGE, line_gap=1.28, max_w=114)

    # 底部总结说明栏
    foot_y = H_PX - 110
    rect(draw, 56, foot_y, 1542, 66, GRAY_BG, "#B6C6D6", width=1.6, radius=9)
    draw_txt(
        draw, 827, foot_y + 33,
        "每脉冲仅写本地页锁定参数块 + 1 次图发射；跨槽事件边严保散射状态顺序，释放卷积/回传与下帧散射并发",
        pt=7.2, color=INK, max_w=1500,
    )

    xdu.save_figure(img, HERE / "fig3_12.png")


if __name__ == "__main__":
    make_fig3_12()
