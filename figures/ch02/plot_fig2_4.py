r"""
图 2.4  复高斯白噪声分量概率密度与功率谱密度仿真（1×2 横排双子图）
典型仿真参数：
  T_0 = 290 K, B_n = 20 MHz, NF = 4 dB (F_n = 10^0.4), f_s = 60 MHz,
  样本数 N_sim = 500,000 个复采样点, 随机种子 seed = 12345。
算法：严格按 Box-Muller 变换生成独立复高斯白噪声样本。
输出：figures/ch02/fig2_4.png (14.0 cm 宽, 300 DPI, 2x 超采样抗锯齿)
"""

import math
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

COMMON_DIR = Path(__file__).resolve().parent.parent / "common"
sys.path.insert(0, str(COMMON_DIR))
import xdu_plot_style as xdu


def draw_polyline_clipped(img: Image.Image, box: tuple[float, float, float, float],
                          pts: list[tuple[float, float]], color: str, width: int = 4):
    """在坐标轴内部裁剪绘制实线折线。"""
    x1, y1, x2, y2 = [int(round(v)) for v in box]
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    if len(pts) >= 2:
        ld.line(pts, fill=color, width=width, joint="curve")
    crop_box = (x1 + 2, y1 + 2, x2 - 2, y2 - 2)
    cropped = layer.crop(crop_box)
    img.paste(cropped, (x1 + 2, y1 + 2), cropped)


def draw_dashed_clipped(img: Image.Image, box: tuple[float, float, float, float],
                        x_a: float, y_a: float, x_b: float, y_b: float,
                        color: str, width: int = 4, dash: int = 20, gap: int = 14):
    """在坐标轴内部裁剪绘制虚线。"""
    x1, y1, x2, y2 = [int(round(v)) for v in box]
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    xdu.draw_dashed_line(ld, x_a, y_a, x_b, y_b, fill=color, width=width, dash=dash, gap=gap)
    crop_box = (x1 + 2, y1 + 2, x2 - 2, y2 - 2)
    cropped = layer.crop(crop_box)
    img.paste(cropped, (x1 + 2, y1 + 2), cropped)


def draw_subplot_axes(img: Image.Image, draw: ImageDraw.ImageDraw,
                      box: tuple[float, float, float, float],
                      xmin: float, xmax: float, ymin: float, ymax: float,
                      xticks: list[float], yticks: list[float],
                      xlabel: str, ylabel: str, subcaption: str,
                      tick_pt: float = 8.8, label_pt: float = 9.5,
                      title_pt: float = 9.8, y_label_center_offset: int = 258):
    """基于 xdu_plot_style 绘制子图坐标轴，并独立绘制不裁切的旋转纵轴标题。"""
    mx, my = xdu.draw_axes_2d(
        img, draw, box,
        xmin=xmin, xmax=xmax, ymin=ymin, ymax=ymax,
        xticks=xticks, yticks=yticks,
        xlabel="", ylabel="",
        tick_pt=tick_pt, label_pt=label_pt,
        y_label_offset=320
    )
    ytmp = Image.new("RGBA", (1200, 220), (255, 255, 255, 0))
    yd = ImageDraw.Draw(ytmp)
    xdu.draw_rich(yd, 600, 110, ylabel, pt=label_pt, fill=xdu.PALETTE["black"], anchor="mm")
    yrot = ytmp.rotate(90, expand=True)
    paste_x = int(round(box[0] - y_label_center_offset - yrot.width / 2))
    paste_y = int(round((box[1] + box[3]) / 2 - yrot.height / 2))
    img.paste(yrot, (paste_x, paste_y), yrot)

    xdu.draw_rich(draw, (box[0] + box[2]) / 2, box[3] + 128, xlabel, pt=label_pt)
    xdu.draw_rich(draw, (box[0] + box[2]) / 2, box[3] + 220, subcaption, pt=title_pt)
    return mx, my


def welch_psd_complex(x: np.ndarray, fs: float, nfft: int = 1024, overlap: float = 0.5):
    """使用 Hann 窗 Welch 周期图法估计复基带信号双边功率谱密度 (W/Hz)。"""
    step = int(round(nfft * (1.0 - overlap)))
    win = np.hanning(nfft)
    win_energy = np.sum(win ** 2)
    n_seg = (len(x) - nfft) // step + 1
    acc = np.zeros(nfft, dtype=np.float64)
    for idx in range(n_seg):
        seg = x[idx * step : idx * step + nfft] * win
        spec = np.fft.fft(seg, n=nfft)
        acc += (spec.real ** 2 + spec.imag ** 2)
    psd = acc / (n_seg * fs * win_energy)
    freqs = np.fft.fftshift(np.fft.fftfreq(nfft, d=1.0 / fs))
    psd_shifted = np.fft.fftshift(psd)
    return freqs, psd_shifted, n_seg


def main():
    # ==================== 典型物理仿真参数 ====================
    k_B = 1.380649e-23
    T0 = 290.0
    B_n = 20.0e6
    NF_db = 4.0
    F_n = 10.0 ** (NF_db / 10.0)
    f_s = 60.0e6

    P_n = k_B * T0 * B_n * F_n
    sigma_n = math.sqrt(P_n / 2.0)
    psd_theory_w_hz = P_n / f_s
    psd_theory_dbm_hz = 10.0 * math.log10(psd_theory_w_hz / 1.0e-3)

    N_sim = 500_000  # 5×10^5 个复采样点

    # ==================== Box-Muller 变换生成复高斯白噪声 ====================
    rng = np.random.default_rng(12345)
    # 保证 U1 在 (0, 1] 内，避免 ln(0)
    u1 = 1.0 - rng.random(N_sim, dtype=np.float64)
    u2 = rng.random(N_sim, dtype=np.float64)
    r = np.sqrt(-2.0 * np.log(u1))
    theta = 2.0 * np.pi * u2
    z_i = r * np.cos(theta)
    z_q = r * np.sin(theta)

    n_i = sigma_n * z_i
    n_q = sigma_n * z_q
    n_complex = n_i + 1j * n_q

    # ==================== 统计校验量输出 ====================
    sim_power = float(np.mean(n_i ** 2 + n_q ** 2))
    power_rel_err = (sim_power - P_n) / P_n * 100.0
    sim_power_dbm = 10.0 * math.log10(sim_power / 1.0e-3)
    theory_power_dbm = 10.0 * math.log10(P_n / 1.0e-3)
    mean_zi = float(np.mean(z_i))
    std_zi = float(np.std(z_i, ddof=1))
    mean_zq = float(np.mean(z_q))
    std_zq = float(np.std(z_q, ddof=1))
    corr_iq = float(np.corrcoef(z_i, z_q)[0, 1])

    freqs_hz, psd_w_hz, n_seg = welch_psd_complex(n_complex, fs=f_s, nfft=1024, overlap=0.5)
    psd_dbm_hz = 10.0 * np.log10(psd_w_hz / 1.0e-3)
    psd_mean_dbm_hz = float(np.mean(psd_dbm_hz))
    psd_std_db = float(np.std(psd_dbm_hz, ddof=1))
    psd_max_dev_db = float(np.max(np.abs(psd_dbm_hz - psd_theory_dbm_hz)))

    # 经验分布与理论分布（归一化变量）
    hist_edges = np.linspace(-4.0, 4.0, 41)  # 40 bins, 宽度 0.2
    hist_centers = 0.5 * (hist_edges[:-1] + hist_edges[1:])
    pdf_i, _ = np.histogram(z_i, bins=hist_edges, density=True)

    q_edges = np.linspace(-4.0, 4.0, 25)    # 24 bins 供虚部空心圆标记，视觉清晰不拥挤
    q_centers = 0.5 * (q_edges[:-1] + q_edges[1:])
    pdf_q, _ = np.histogram(z_q, bins=q_edges, density=True)

    x_grid = np.linspace(-4.0, 4.0, 401)
    pdf_theory = (1.0 / np.sqrt(2.0 * np.pi)) * np.exp(-0.5 * x_grid ** 2)

    print("===== 2.4 节复高斯白噪声仿真统计结果 =====")
    print(f"N_sim            = {N_sim}")
    print(f"F_n              = {F_n:.6f}")
    print(f"P_n (theory)     = {P_n:.6e} W ({theory_power_dbm:.4f} dBm)")
    print(f"P_n (sim)        = {sim_power:.6e} W ({sim_power_dbm:.4f} dBm), rel_err = {power_rel_err:+.4f}%")
    print(f"sigma_n (theory) = {sigma_n:.6e} W^(1/2)")
    print(f"z_I mean / std   = {mean_zi:+.5f} / {std_zi:.5f}")
    print(f"z_Q mean / std   = {mean_zq:+.5f} / {std_zq:.5f}")
    print(f"corr(z_I, z_Q)   = {corr_iq:+.5f}")
    print(f"Welch segments   = {n_seg} (NFFT=1024, 50% overlap, Hann)")
    print(f"PSD theory       = {psd_theory_dbm_hz:.4f} dBm/Hz ({psd_theory_w_hz:.6e} W/Hz)")
    print(f"PSD sim mean     = {psd_mean_dbm_hz:.4f} dBm/Hz, std = {psd_std_db:.4f} dB, max_dev = {psd_max_dev_db:.4f} dB")

    # ==================== 画布布局（14.0 cm x 5.8 cm @ 300 DPI, 2x） ====================
    width_cm = 14.0
    height_cm = 5.8
    img, draw, W, H = xdu.new_canvas(height_cm=height_cm, width_cm=width_cm)

    # 1x2 横排子图框
    y1, y2 = 65, 995
    box_a = (365, y1, 1545, y2)
    box_b = (2090, y1, 3255, y2)

    # ---------- (a) 实部与虚部概率密度拟合 ----------
    mx_a, my_a = draw_subplot_axes(
        img, draw, box_a,
        xmin=-4.0, xmax=4.0, ymin=0.0, ymax=0.52,
        xticks=[-4, -2, 0, 2, 4],
        yticks=[0.0, 0.1, 0.2, 0.3, 0.4, 0.5],
        xlabel="归一化幅度 [i]x[/i] / [i]σ[/i]\u200a[sub]n[/sub]",
        ylabel="概率密度",
        subcaption="(a) 实部与虚部概率密度分布",
        y_label_center_offset=230
    )

    # 实部直方图（浅蓝填充 + 深蓝边框）
    bar_layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    bd = ImageDraw.Draw(bar_layer)
    for left, right, val in zip(hist_edges[:-1], hist_edges[1:], pdf_i):
        bx1 = mx_a(left)
        bx2 = mx_a(right)
        by1 = my_a(val)
        by2 = my_a(0.0)
        bd.rectangle([bx1, by1, bx2, by2], fill=(220, 234, 247, 225), outline=xdu.PALETTE["blue_mid"], width=2)
    crop_a = (int(box_a[0]) + 2, int(box_a[1]) + 2, int(box_a[2]) - 2, int(box_a[3]) - 2)
    img.paste(bar_layer.crop(crop_a), (crop_a[0], crop_a[1]), bar_layer.crop(crop_a))

    # 理论高斯曲线（深红实线）
    pts_th = [(mx_a(xv), my_a(yv)) for xv, yv in zip(x_grid, pdf_theory)]
    draw_polyline_clipped(img, box_a, pts_th, xdu.PALETTE["red"], width=5)

    # 虚部经验概率密度（深绿空心圆标记）
    mk_layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    md = ImageDraw.Draw(mk_layer)
    rad = 9
    for xc, yv in zip(q_centers, pdf_q):
        px, py = mx_a(xc), my_a(yv)
        md.ellipse([px - rad, py - rad, px + rad, py + rad], fill=(255, 255, 255, 255),
                   outline=xdu.PALETTE["green"], width=4)
    img.paste(mk_layer.crop(crop_a), (crop_a[0], crop_a[1]), mk_layer.crop(crop_a))

    # (a) 图例（置于左上角空白区，留足边距不遮挡数据）
    leg_a = (box_a[0] + 24, box_a[1] + 22, box_a[0] + 432, box_a[1] + 250)
    draw.rectangle(leg_a, fill="#FFFFFF", outline="#9AA8B6", width=2)
    # 项 1：实部仿真
    y_l1 = leg_a[1] + 44
    draw.rectangle([leg_a[0] + 24, y_l1 - 13, leg_a[0] + 84, y_l1 + 13],
                   fill="#DCEAF7", outline=xdu.PALETTE["blue_mid"], width=2)
    xdu.draw_rich(draw, leg_a[0] + 104, y_l1, "实部仿真", pt=8.4, anchor="lm")
    # 项 2：虚部仿真
    y_l2 = leg_a[1] + 114
    cx_m = leg_a[0] + 54
    draw.ellipse([cx_m - 9, y_l2 - 9, cx_m + 9, y_l2 + 9],
                 fill="#FFFFFF", outline=xdu.PALETTE["green"], width=4)
    xdu.draw_rich(draw, leg_a[0] + 104, y_l2, "虚部仿真", pt=8.4, anchor="lm")
    # 项 3：理论高斯
    y_l3 = leg_a[1] + 184
    draw.line([(leg_a[0] + 24, y_l3), (leg_a[0] + 84, y_l3)], fill=xdu.PALETTE["red"], width=5)
    xdu.draw_rich(draw, leg_a[0] + 104, y_l3, "理论高斯", pt=8.4, anchor="lm")

    # ---------- (b) 复高斯白噪声功率谱密度 ----------
    mx_b, my_b = draw_subplot_axes(
        img, draw, box_b,
        xmin=-30.0, xmax=30.0, ymin=-178.4, ymax=-170.0,
        xticks=[-30, -15, 0, 15, 30],
        yticks=[-178, -176, -174, -172, -170],
        xlabel="基带频率 [i]f[/i] / MHz",
        ylabel="功率谱密度 [i]S[/i]\u200a[sub]n[/sub]([i]f[/i]) / (dBm/Hz)",
        subcaption="(b) 基带功率谱密度",
        y_label_center_offset=295
    )

    # 仿真 Welch 功率谱（中蓝色实线，避免压住红色理论参考线）
    pts_psd = [(mx_b(fv * 1e-6), my_b(pv)) for fv, pv in zip(freqs_hz, psd_dbm_hz)]
    draw_polyline_clipped(img, box_b, pts_psd, "#356493", width=3)

    # 理论平坦功率谱（深红虚线）
    draw_dashed_clipped(
        img, box_b,
        mx_b(-30.0), my_b(psd_theory_dbm_hz),
        mx_b(30.0), my_b(psd_theory_dbm_hz),
        color=xdu.PALETTE["red"], width=5, dash=24, gap=14
    )

    # (b) 图例（置于右上角空白区，留足左右与上下边距）
    leg_b = (box_b[2] - 505, box_b[1] + 22, box_b[2] - 24, box_b[1] + 178)
    draw.rectangle(leg_b, fill="#FFFFFF", outline="#9AA8B6", width=2)
    y_b1 = leg_b[1] + 44
    draw.line([(leg_b[0] + 24, y_b1), (leg_b[0] + 88, y_b1)], fill="#356493", width=4)
    xdu.draw_rich(draw, leg_b[0] + 108, y_b1, "仿真功率谱", pt=8.4, anchor="lm")
    y_b2 = leg_b[1] + 114
    xdu.draw_dashed_line(draw, leg_b[0] + 24, y_b2, leg_b[0] + 88, y_b2,
                         fill=xdu.PALETTE["red"], width=5, dash=18, gap=10)
    xdu.draw_rich(draw, leg_b[0] + 108, y_b2, "理论功率谱", pt=8.4, anchor="lm")

    # 重绘四边框确保干净闭合
    for bx in (box_a, box_b):
        draw.rectangle([bx[0], bx[1], bx[2], bx[3]], outline=xdu.PALETTE["black"], width=4)

    out_path = Path(__file__).resolve().parent / "fig2_4.png"
    xdu.save_figure(img, out_path, width_cm=width_cm)
    print("Saved clean 1x2 fig2_4.png")


if __name__ == "__main__":
    main()
