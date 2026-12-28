r"""
图 2.1  线性调频信号时域实部与瞬时频率（1×2 横排双子图，无多余图内文字标注）
参数：B = 25 MHz, T_p = 2 μs, f_s = 60 MHz, 基带中心频率 0 Hz。
输出：figures/ch02/fig2_1.png (14.0 cm 宽, 300 DPI, 2x 超采样抗锯齿)
"""

import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

COMMON_DIR = Path(__file__).resolve().parent.parent / "common"
sys.path.insert(0, str(COMMON_DIR))
import xdu_plot_style as xdu


def draw_polyline_clipped(img: Image.Image, box: tuple[float, float, float, float],
                          pts: list[tuple[float, float]], color: str, width: int = 4):
    """在坐标轴内部裁剪绘制实线折线，避免超界绘制。"""
    x1, y1, x2, y2 = [int(round(v)) for v in box]
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    if len(pts) >= 2:
        ld.line(pts, fill=color, width=width, joint="curve")
    crop_box = (x1 + 2, y1 + 2, x2 - 2, y2 - 2)
    cropped = layer.crop(crop_box)
    img.paste(cropped, (x1 + 2, y1 + 2), cropped)


def draw_subplot_axes(img: Image.Image, draw: ImageDraw.ImageDraw,
                      box: tuple[float, float, float, float],
                      xmin: float, xmax: float, ymin: float, ymax: float,
                      xticks: list[float], yticks: list[float],
                      xlabel: str, ylabel: str, subcaption: str,
                      tick_pt: float = 8.8, label_pt: float = 9.5,
                      title_pt: float = 9.8, y_label_center_offset: int = 248):
    """基于 xdu_plot_style 绘制子图坐标轴，并独立绘制不裁切的旋转纵轴标题。"""
    mx, my = xdu.draw_axes_2d(
        img, draw, box,
        xmin=xmin, xmax=xmax, ymin=ymin, ymax=ymax,
        xticks=xticks, yticks=yticks,
        xlabel="", ylabel="",
        tick_pt=tick_pt, label_pt=label_pt,
        y_label_offset=310
    )
    ytmp = Image.new("RGBA", (1100, 220), (255, 255, 255, 0))
    yd = ImageDraw.Draw(ytmp)
    xdu.draw_rich(yd, 550, 110, ylabel, pt=label_pt, fill=xdu.PALETTE["black"], anchor="mm")
    yrot = ytmp.rotate(90, expand=True)
    paste_x = int(round(box[0] - y_label_center_offset - yrot.width / 2))
    paste_y = int(round((box[1] + box[3]) / 2 - yrot.height / 2))
    img.paste(yrot, (paste_x, paste_y), yrot)

    xdu.draw_rich(draw, (box[0] + box[2]) / 2, box[3] + 128, xlabel, pt=label_pt)
    xdu.draw_rich(draw, (box[0] + box[2]) / 2, box[3] + 220, subcaption, pt=title_pt)
    return mx, my


def main():
    # ==================== 物理仿真参数 ====================
    B = 25e6          # 调频带宽 25 MHz
    Tp = 2.0e-6       # 脉冲宽度 2 μs
    K = B / Tp        # 调频斜率 12.5 MHz/μs

    t_dense = np.linspace(0.0, Tp, 2401)
    phase_dense = 2.0 * np.pi * (-0.5 * B * t_dense + 0.5 * K * t_dense ** 2)
    u_real_dense = np.cos(phase_dense)

    # ==================== 画布布局（14.0 cm x 5.6 cm @ 300 DPI, 2x） ====================
    width_cm = 14.0
    height_cm = 5.6
    img, draw, W, H = xdu.new_canvas(height_cm=height_cm, width_cm=width_cm)

    # 1x2 横排子图框（宽 3308 x 高 1323）
    y1, y2 = 65, 965
    box_a = (365, y1, 1565, y2)
    box_b = (2050, y1, 3250, y2)

    # ---------- (a) 时域复包络实部 ----------
    mx_a, my_a = draw_subplot_axes(
        img, draw, box_a,
        xmin=0.0, xmax=2.0, ymin=-1.25, ymax=1.25,
        xticks=[0.0, 0.5, 1.0, 1.5, 2.0],
        yticks=[-1.0, -0.5, 0.0, 0.5, 1.0],
        xlabel="时间 [i]t[/i] / μs",
        ylabel="实部 Re{[i]u[/i]([i]t[/i])}",
        subcaption="(a) 时域复包络实部",
        y_label_center_offset=248
    )
    pts_a = [(mx_a(tv * 1e6), my_a(yv)) for tv, yv in zip(t_dense, u_real_dense)]
    draw_polyline_clipped(img, box_a, pts_a, xdu.PALETTE["blue"], width=4)

    # ---------- (b) 基带瞬时频率 ----------
    mx_b, my_b = draw_subplot_axes(
        img, draw, box_b,
        xmin=0.0, xmax=2.0, ymin=-16.0, ymax=16.0,
        xticks=[0.0, 0.5, 1.0, 1.5, 2.0],
        yticks=[-15, -10, -5, 0, 5, 10, 15],
        xlabel="时间 [i]t[/i] / μs",
        ylabel="瞬时频率 [i]f[/i]\u200a[sub]i[/sub]([i]t[/i]) / MHz",
        subcaption="(b) 基带瞬时频率",
        y_label_center_offset=248
    )
    pts_b = [(mx_b(0.0), my_b(-12.5)), (mx_b(2.0), my_b(12.5))]
    draw_polyline_clipped(img, box_b, pts_b, xdu.PALETTE["blue"], width=5)

    # 重绘四边框确保闭合干净
    for bx in (box_a, box_b):
        draw.rectangle([bx[0], bx[1], bx[2], bx[3]], outline=xdu.PALETTE["black"], width=4)

    out_path = Path(__file__).resolve().parent / "fig2_1.png"
    xdu.save_figure(img, out_path, width_cm=width_cm)
    print("Saved clean 1x2 fig2_1.png")


if __name__ == "__main__":
    main()
