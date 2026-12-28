r"""
图 2.15  机械扫描雷达距离—方位海面散射网格与波束照射示意（1×2 双面板）
  (a) 俯视极坐标海面散射网格与三方位受照扇元
  (b) 纵剖面岸基掠射几何与回波合成链路
输出：figures/ch02/fig2_15.png (14.0 cm 宽, 300 DPI, 2x 超采样抗锯齿)
"""

import math
import sys
from pathlib import Path
from PIL import Image, ImageDraw

COMMON_DIR = Path(__file__).resolve().parent.parent / "common"
sys.path.insert(0, str(COMMON_DIR))
import xdu_plot_style as xdu


def rich_width(draw: ImageDraw.ImageDraw, text: str, pt: float) -> float:
    return sum(draw.textlength(seg, font=fnt) for seg, fnt, _ in xdu.parse_rich(text, pt))


def polar_pt(ox: float, oy: float, r: float, deg_from_north: float):
    """北向 0° 顺时针方位角转像素坐标（y 向下为正）。"""
    rad = math.radians(deg_from_north)
    return ox + r * math.sin(rad), oy - r * math.cos(rad)


def annular_sector_poly(ox: float, oy: float, r1: float, r2: float,
                        az1: float, az2: float, steps: int = 24):
    pts = []
    for k in range(steps + 1):
        az = az1 + (az2 - az1) * k / steps
        pts.append(polar_pt(ox, oy, r2, az))
    for k in range(steps, -1, -1):
        az = az1 + (az2 - az1) * k / steps
        pts.append(polar_pt(ox, oy, r1, az))
    return pts


def draw_arc_poly(draw: ImageDraw.ImageDraw, ox: float, oy: float, r: float,
                  az1: float, az2: float, fill: str, width: int = 3, steps: int = 40):
    pts = [polar_pt(ox, oy, r, az1 + (az2 - az1) * k / steps) for k in range(steps + 1)]
    draw.line(pts, fill=fill, width=width, joint="curve")


def main():
    width_cm = 14.0
    height_cm = 6.8
    img, draw, W, H = xdu.new_canvas(height_cm=height_cm, width_cm=width_cm)

    pa = (36, 36, 1665, H - 115)
    pb = (1715, 36, W - 36, H - 115)

    for p in (pa, pb):
        draw.rounded_rectangle(p, radius=16, fill=xdu.PALETTE["panel_bg"],
                               outline=xdu.PALETTE["panel_edge"], width=3)

    # ==================== (a) 俯视海面散射网格与三方位受照扇元 ====================
    ox, oy = 315, 1320
    r_vals = [340, 480, 620, 760, 900, 1040]  # 留足顶部图例与底部标注空间
    az_edges = [14, 26, 38, 50, 62, 74]       # 5 个方位格，中心受照格为 [38, 50]

    # 高亮 3 个受照方位扇区
    overlay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    od.polygon(annular_sector_poly(ox, oy, r_vals[0], r_vals[-1], az_edges[1], az_edges[2]),
               fill=(220, 234, 247, 180))
    od.polygon(annular_sector_poly(ox, oy, r_vals[0], r_vals[-1], az_edges[3], az_edges[4]),
               fill=(220, 234, 247, 180))
    od.polygon(annular_sector_poly(ox, oy, r_vals[0], r_vals[-1], az_edges[2], az_edges[3]),
               fill=(173, 206, 236, 205))
    od.polygon(annular_sector_poly(ox, oy, r_vals[2], r_vals[3], az_edges[2], az_edges[3]),
               fill=(255, 224, 194, 240))
    img.paste(overlay, (0, 0), overlay)

    # 极坐标网格
    for az in az_edges:
        p1 = polar_pt(ox, oy, r_vals[0], az)
        p2 = polar_pt(ox, oy, r_vals[-1], az)
        draw.line([p1, p2], fill="#6D7E91", width=3)
    for az in (az_edges[0], az_edges[-1]):
        p1 = polar_pt(ox, oy, r_vals[0], az)
        xdu.draw_dashed_line(draw, ox, oy, p1[0], p1[1], fill="#9AA8B6", width=2, dash=12, gap=10)
    for rv in r_vals:
        draw_arc_poly(draw, ox, oy, rv, az_edges[0], az_edges[-1], fill="#6D7E91", width=3)

    # 重绘高亮单元边框
    cell_poly = annular_sector_poly(ox, oy, r_vals[2], r_vals[3], az_edges[2], az_edges[3])
    draw.polygon(cell_poly, outline=xdu.PALETTE["orange"], width=5)

    # 雷达波束中心轴与 3 dB 边界（仅画到外弧，不穿透扇区编号文字）
    beam_az = 45.0
    pb_end = polar_pt(ox, oy, r_vals[-1] + 22, beam_az)
    xdu.draw_dashed_line(draw, ox, oy, pb_end[0], pb_end[1],
                         fill=xdu.PALETTE["red"], width=5, dash=18, gap=12)
    for d_az in (-14.0, 14.0):
        p_edge = polar_pt(ox, oy, r_vals[-1] + 14, beam_az + d_az)
        xdu.draw_dashed_line(draw, ox, oy, p_edge[0], p_edge[1],
                             fill=xdu.PALETTE["red"], width=3, dash=12, gap=10)

    # 雷达原点与北向参考线
    xdu.draw_arrow(draw, ox, oy, ox, oy - 310, fill=xdu.PALETTE["black"], width=4, head_len=20, head_w=10)
    xdu.draw_rich(draw, ox - 28, oy - 295, "北(0°)", pt=8.0, anchor="rm")
    draw.ellipse([ox - 16, oy - 16, ox + 16, oy + 16], fill=xdu.PALETTE["blue"], outline="#FFFFFF", width=3)
    xdu.draw_rich(draw, ox + 10, oy + 52, "雷达站 [i]O[/i]", pt=8.4, anchor="mm")

    # 方位角 θ_a(t_m) 弧标与带底色文字（清晰无压线）
    draw_arc_poly(draw, ox, oy, 200, 0, beam_az, fill=xdu.PALETTE["red"], width=3)
    draw.rectangle([ox + 20, oy - 285, ox + 172, oy - 220], fill=xdu.PALETTE["panel_bg"])
    xdu.draw_rich(draw, ox + 96, oy - 252, "[i]θ[/i][sub]a[/sub]([i]t[/i][sub]m[/sub])",
                  pt=7.8, fill=xdu.PALETTE["red"])

    # 机械扫描旋转方向箭头 ω（从 61° 起画，与 j_c+1 标签完全分离）
    w_r = 1155
    draw_arc_poly(draw, ox, oy, w_r, 61, 74, fill=xdu.PALETTE["blue"], width=5)
    p_w1 = polar_pt(ox, oy, w_r, 73.0)
    p_w2 = polar_pt(ox, oy, w_r, 75.8)
    xdu.draw_arrow(draw, p_w1[0], p_w1[1], p_w2[0], p_w2[1],
                   fill=xdu.PALETTE["blue"], width=5, head_len=22, head_w=12)
    p_wl = polar_pt(ox, oy, w_r + 74, 67)
    xdu.draw_rich(draw, p_wl[0] + 15, p_wl[1] - 8, "扫描 [i]ω[/i]", pt=8.2, fill=xdu.PALETTE["blue"])

    # 三个受照方位扇元标签（位于外弧外侧 68 px，与波束红线完全分离）
    for az_mid, lbl in [(32, "[i]j[/i][sub]c[/sub]−1"),
                        (44, "[i]j[/i][sub]c[/sub]"),
                        (56, "[i]j[/i][sub]c[/sub]+1")]:
        pl = polar_pt(ox, oy, r_vals[-1] + 68, az_mid)
        xdu.draw_rich(draw, pl[0], pl[1], lbl, pt=8.4, fill=xdu.PALETTE["blue"])

    # R_min, R_max 标注（置于最左/最右外缘空白处，不与说明框冲突）
    p_rmin = polar_pt(ox, oy, r_vals[0], 77.5)
    xdu.draw_rich(draw, p_rmin[0] + 50, p_rmin[1] + 24, "[i]R[/i][sub]min[/sub]", pt=8.0)
    p_rmax = polar_pt(ox, oy, r_vals[-1], 14.0)
    xdu.draw_rich(draw, p_rmax[0] - 80, p_rmax[1] + 8, "[i]R[/i][sub]max[/sub]", pt=8.0)

    # 高亮单元 (j_c, i) 说明框（宽 680 px × 高 236 px，确保四边留足内边距）
    pc_cell = polar_pt(ox, oy, 0.5 * (r_vals[2] + r_vals[3]), 44)
    note_x, note_y = 1265, 1245
    note_w, note_h = 680, 236
    note_lines = [
        "散射单元 ([i]j[/i][sub]c[/sub], [i]i[/i])",
        "斜距 [i]R[/i][sub]i[/sub]，步长 Δ[i]R[/i] × Δ[i]θ[/i]",
        "面积 [i]A[/i][sub]i[/sub] = [i]R[/i][sub]i[/sub]Δ[i]R[/i]Δ[i]θ[/i][sub]rad[/sub]"
    ]
    assert max(rich_width(draw, ln, 7.2) for ln in note_lines) <= note_w - 30
    xdu.draw_box(draw, note_x - note_w / 2, note_y - note_h / 2,
                 note_x + note_w / 2, note_y + note_h / 2,
                 fill="#FFFFFF", outline=xdu.PALETTE["orange"], width=3, radius=12)
    xdu.draw_rich_multiline(draw, note_x, note_y, note_lines, pt=7.2, line_gap=1.34)
    xdu.draw_arrow(draw, note_x - note_w / 2, note_y - 45, pc_cell[0] + 22, pc_cell[1] + 24,
                   fill=xdu.PALETTE["orange"], width=3, head_len=18, head_w=9)

    # 左上小图例说明（置于清晰白色顶部留白区）
    xdu.draw_rich(draw, pa[0] + 38, pa[1] + 48, "红色虚线：波束主瓣", pt=7.8,
                  fill=xdu.PALETTE["red"], anchor="lm")
    xdu.draw_rich(draw, pa[0] + 38, pa[1] + 104, "蓝色扇区：当前3个受照方位", pt=7.8,
                  fill=xdu.PALETTE["blue"], anchor="lm")

    # ==================== (b) 纵剖面掠射几何与回波合成链路 ====================
    sea_y = 595
    rad_x = 1885
    rad_top_y = 225
    patch_x = 2815

    # 海面与浅蓝海水区
    draw.rectangle([pb[0] + 35, sea_y, pb[2] - 35, sea_y + 72], fill="#E6F1FA", outline=None)
    draw.line([(pb[0] + 35, sea_y), (pb[2] - 35, sea_y)], fill=xdu.PALETTE["blue"], width=5)
    xdu.draw_rich(draw, pb[2] - 48, sea_y + 38, "海面 ([i]z[/i] = 0)",
                  pt=7.8, fill=xdu.PALETTE["blue"], anchor="rm")

    # 岸基铁塔与天线
    draw.rectangle([rad_x - 20, rad_top_y + 18, rad_x + 20, sea_y], fill="#D8E0E8",
                   outline=xdu.PALETTE["black"], width=3)
    draw.ellipse([rad_x - 16, rad_top_y - 16, rad_x + 16, rad_top_y + 16],
                 fill=xdu.PALETTE["blue"], outline="#FFFFFF", width=3)

    # 架高 h_r 标尺
    hx = rad_x - 68
    draw.line([(hx, rad_top_y), (hx, sea_y)], fill=xdu.PALETTE["black"], width=3)
    draw.line([(hx - 14, rad_top_y), (hx + 14, rad_top_y)], fill=xdu.PALETTE["black"], width=3)
    draw.line([(hx - 14, sea_y), (hx + 14, sea_y)], fill=xdu.PALETTE["black"], width=3)
    xdu.draw_rich(draw, hx - 14, (rad_top_y + sea_y) / 2, "[i]h[/i][sub]r[/sub]", pt=8.6, anchor="rm")

    # 水平参考线与波束俯仰指向 φ_a
    xdu.draw_dashed_line(draw, rad_x + 18, rad_top_y, pb[2] - 70, rad_top_y,
                         fill="#8A99A8", width=3, dash=14, gap=10)
    beam_end_x, beam_end_y = 3075, 365
    xdu.draw_dashed_line(draw, rad_x + 18, rad_top_y, beam_end_x, beam_end_y,
                         fill=xdu.PALETTE["red"], width=4, dash=18, gap=12)
    xdu.draw_rich(draw, 2975, 305, "波束轴 [i]φ[/i][sub]a[/sub]", pt=7.8, fill=xdu.PALETTE["red"])

    # 斜距线 R_i
    draw.line([(rad_x + 14, rad_top_y + 8), (patch_x, sea_y)], fill=xdu.PALETTE["black"], width=4)
    xdu.draw_rich(draw, 2415, 385, "斜距 [i]R[/i][sub]i[/sub]", pt=8.2)
    # 单元俯仰角 φ_i = -ψ_i（置于水平虚线与斜距线之间的净空偏左下方，不碰红线）
    xdu.draw_rich(draw, 2110, 398, "[i]φ[/i][sub]i[/sub] = −[i]ψ[/i][sub]i[/sub]",
                  pt=7.6, fill=xdu.PALETTE["gray"])

    # 高亮海面散射单元 ΔR（标签略偏右，不与斜距线相交）
    draw.rectangle([patch_x - 80, sea_y - 12, patch_x + 80, sea_y + 12],
                   fill=xdu.PALETTE["orange"], outline=xdu.PALETTE["black"], width=2)
    xdu.draw_rich(draw, patch_x + 58, sea_y - 46, "单元 [i]i[/i] (Δ[i]R[/i])",
                  pt=7.8, fill=xdu.PALETTE["orange"])

    # 掠射角 ψ_i 标注
    psi_arc_r = 165
    ang_line = math.degrees(math.atan2(sea_y - rad_top_y, patch_x - rad_x))
    arc_pts = []
    for k in range(17):
        a = math.radians(180.0 - ang_line * k / 16.0)
        arc_pts.append((patch_x + psi_arc_r * math.cos(a), sea_y - psi_arc_r * math.sin(a)))
    draw.line(arc_pts, fill=xdu.PALETTE["green"], width=4)
    xdu.draw_rich(draw, patch_x - 210, sea_y - 42, "[i]ψ[/i][sub]i[/sub]", pt=8.4, fill=xdu.PALETTE["green"])

    # 地距 R_{g,i} 标尺
    gy = sea_y + 114
    draw.line([(rad_x, gy), (patch_x, gy)], fill=xdu.PALETTE["black"], width=3)
    draw.line([(rad_x, gy - 14), (rad_x, gy + 14)], fill=xdu.PALETTE["black"], width=3)
    draw.line([(patch_x, gy - 14), (patch_x, gy + 14)], fill=xdu.PALETTE["black"], width=3)
    xdu.draw_rich(draw, (rad_x + patch_x) / 2, gy + 40, "地距 [i]R[/i][sub]g,i[/sub]", pt=8.2)

    # 分隔虚线
    div_y = 820
    xdu.draw_dashed_line(draw, pb[0] + 45, div_y, pb[2] - 45, div_y,
                         fill=xdu.PALETTE["panel_edge"], width=3, dash=14, gap=10)

    # 下半部分：单脉冲合成流程
    xdu.draw_rich(draw, (pb[0] + pb[2]) / 2, 872, "单脉冲海杂波合成与复合回波叠加",
                  pt=8.6, fill=xdu.PALETTE["blue"])

    by1, by2 = 1042, 1300
    bw_s, bh_s = 455, 152
    c1x, c2x, c3x = 1985, 2500, 3015

    boxes_spec = [
        (c1x, ["三方位相干叠加", "[i]c[/i][sub]i[/sub]([i]m[/i]) (Δ[i]R[/i])"],
         xdu.PALETTE["blue_light"], xdu.PALETTE["blue"]),
        (c2x, ["采样网格映射", "[i]h[/i][sub]c[/sub]([i]m[/i], [i]k[/i]) (Δ[i]R[/i][sub]s[/sub])"],
         xdu.PALETTE["blue_light"], xdu.PALETTE["blue"]),
        (c3x, ["快时间波形卷积", "[i]s[/i][sub]c[/sub] = [i]h[/i][sub]c[/sub] * [i]u[/i]"],
         xdu.PALETTE["orange_light"], xdu.PALETTE["orange"]),
    ]
    rects = []
    for cx, lns, fl, ol in boxes_spec:
        max_w = max(rich_width(draw, ln, 6.8) for ln in lns)
        assert max_w <= bw_s - 20, f"Box overflow: {lns} width={max_w:.1f}"
        r = (cx - bw_s / 2, by1 - bh_s / 2, cx + bw_s / 2, by1 + bh_s / 2)
        xdu.draw_box(draw, *r, fill=fl, outline=ol, width=3, radius=12)
        xdu.draw_rich_multiline(draw, cx, by1, lns, pt=6.8, line_gap=1.36)
        rects.append(r)

    xdu.draw_arrow(draw, rects[0][2] + 4, by1, rects[1][0] - 6, by1, fill=xdu.PALETTE["black"], width=4, head_len=16, head_w=8)
    xdu.draw_arrow(draw, rects[1][2] + 4, by1, rects[2][0] - 6, by1, fill=xdu.PALETTE["black"], width=4, head_len=16, head_w=8)

    # 底部复合叠加节点
    b_raw = (2115, by2 - 68, 3240, by2 + 68)
    raw_txt = "复合回波 [i]s[/i]([i]m[/i], [i]k[/i]) = [i]s[/i][sub]t[/sub] + [i]s[/i][sub]c[/sub] + [i]n[/i]"
    assert rich_width(draw, raw_txt, 7.2) <= (b_raw[2] - b_raw[0]) - 24
    xdu.draw_box(draw, *b_raw, fill=xdu.PALETTE["green_light"], outline=xdu.PALETTE["green"], width=4, radius=12)
    xdu.draw_rich(draw, (b_raw[0] + b_raw[2]) / 2, by2, raw_txt, pt=7.2)

    # 卷积结果向下接入复合回波框
    xdu.draw_arrow(draw, c3x, rects[2][3] + 5, c3x, b_raw[1] - 7,
                   fill=xdu.PALETTE["black"], width=4, head_len=16, head_w=8)
    # 左侧目标与噪声注入（文字与箭头完全分离）
    xdu.draw_rich(draw, 1980, by2 - 30, "[i]s[/i][sub]t[/sub]([i]m[/i], [i]k[/i])",
                  pt=7.4, fill=xdu.PALETTE["gray"], anchor="rm")
    xdu.draw_rich(draw, 1980, by2 + 30, "[i]n[/i]([i]m[/i], [i]k[/i])",
                  pt=7.4, fill=xdu.PALETTE["gray"], anchor="rm")
    xdu.draw_arrow(draw, 2000, by2, b_raw[0] - 8, by2,
                   fill=xdu.PALETTE["gray"], width=4, head_len=16, head_w=8)

    # 子图标题
    xdu.draw_rich(draw, (pa[0] + pa[2]) / 2, H - 56, "(a) 俯视距离—方位海面散射网格与波束照射", pt=9.4)
    xdu.draw_rich(draw, (pb[0] + pb[2]) / 2, H - 56, "(b) 纵剖面掠射几何与回波合成链路", pt=9.4)

    out_path = Path(__file__).resolve().parent / "fig2_15.png"
    xdu.save_figure(img, out_path, width_cm=width_cm)
    print("Saved polished fig2_15.png")


if __name__ == "__main__":
    main()
