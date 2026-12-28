r"""
批量仿真并绘制 2.5.4 节四种相干相关海杂波独立仿真结果图（仿陈闹图3-16/3-18/3-20 上1下2经典三子图布局，300 DPI）：
  - fig2_8.png  ：图2.8  相干相关瑞利杂波仿真结果
  - fig2_10.png ：图2.10 相干相关对数正态杂波仿真结果
  - fig2_12.png ：图2.12 相干相关韦布尔杂波仿真结果
  - fig2_14.png ：图2.14 相干相关K分布杂波仿真结果
每张图包含：
  (a) 时域幅度包络波形（连续 2000 脉冲，直观展示平稳与尖峰起伏特征）
  (b) 幅度概率密度分布（仿真直方图 vs 理论曲线）
  (c) 多普勒功率谱密度（Welch 仿真功率谱 vs 理论高斯谱）
"""

import math
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

COMMON_DIR = Path(__file__).resolve().parent.parent / "common"
sys.path.insert(0, str(COMMON_DIR))
import xdu_plot_style as xdu


def erfinv_vec(y: np.ndarray) -> np.ndarray:
    y = np.clip(y, -1.0 + 1e-15, 1.0 - 1e-15)
    a = 0.147
    sgn = np.sign(y)
    ln_term = np.log(1.0 - y * y)
    t1 = 2.0 / (math.pi * a) + 0.5 * ln_term
    x = sgn * np.sqrt(np.maximum(0.0, np.sqrt(t1 * t1 - ln_term / a) - t1))
    erf_ufunc = np.frompyfunc(math.erf, 1, 1)
    coeff = 2.0 / math.sqrt(math.pi)
    for _ in range(3):
        err = erf_ufunc(x).astype(np.float64) - y
        deriv = coeff * np.exp(-x * x)
        x = x - err / deriv
    return x


def bessel_k_scalar(alpha: float, z: float) -> float:
    t = np.linspace(0.0, 6.5, 401)
    dt = t[1] - t[0]
    integrand = np.exp(-z * np.cosh(t)) * np.cosh(alpha * t)
    integrand[0] *= 0.5
    integrand[-1] *= 0.5
    return float(np.sum(integrand) * dt)


def design_gaussian_fir(sigma_f: float, f_dc: float, prf: float, eps_trunc: float = 1e-4):
    m_half = int(math.ceil(prf * math.sqrt(-math.log(eps_trunc)) / (2.0 * math.pi * sigma_f)))
    n = np.arange(-m_half, m_half + 1, dtype=np.float64)
    env = np.exp(-4.0 * (math.pi ** 2) * (sigma_f ** 2) * (n ** 2) / (prf ** 2))
    phase = np.exp(1j * 2.0 * math.pi * f_dc * n / prf)
    h = env * phase
    h /= np.sqrt(np.sum(np.abs(h) ** 2))
    return h


def generate_correlated_gaussian(rng: np.random.Generator, h: np.ndarray,
                                 n_cells: int, n_pulses: int) -> np.ndarray:
    L = len(h)
    n_in = n_pulses + L - 1
    scale = 1.0 / math.sqrt(2.0)
    w = scale * (rng.standard_normal((n_cells, n_in)) + 1j * rng.standard_normal((n_cells, n_in)))
    nfft = 1
    while nfft < n_in + L - 1:
        nfft <<= 1
    H = np.fft.fft(h, n=nfft)
    W = np.fft.fft(w, n=nfft, axis=1)
    y_full = np.fft.ifft(W * H[None, :], n=nfft, axis=1)
    return y_full[:, L - 1 : L - 1 + n_pulses]


def welch_psd_2d(x: np.ndarray, fs: float, nfft: int = 1024, overlap: float = 0.5):
    step = int(round(nfft * (1.0 - overlap)))
    win = np.hanning(nfft)
    win_energy = float(np.sum(win ** 2))
    n_cells, n_pulses = x.shape
    n_seg = (n_pulses - nfft) // step + 1
    acc = np.zeros(nfft, dtype=np.float64)
    for s in range(n_seg):
        seg = x[:, s * step : s * step + nfft] * win[None, :]
        spec = np.fft.fft(seg, n=nfft, axis=1)
        acc += np.mean(spec.real ** 2 + spec.imag ** 2, axis=0)
    psd = acc / (n_seg * fs * win_energy)
    freqs = np.fft.fftshift(np.fft.fftfreq(nfft, d=1.0 / fs))
    return freqs, np.fft.fftshift(psd), n_cells * n_seg


def draw_polyline_clipped(img: Image.Image, box: tuple[float, float, float, float],
                          pts: list[tuple[float, float]], color: str, width: int = 3):
    x1, y1, x2, y2 = [int(round(v)) for v in box]
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    if len(pts) >= 2:
        ld.line(pts, fill=color, width=width, joint="curve")
    crop_box = (x1 + 2, y1 + 2, x2 - 2, y2 - 2)
    cropped = layer.crop(crop_box)
    img.paste(cropped, (x1 + 2, y1 + 2), cropped)


def draw_dashed_polyline_clipped(img: Image.Image, box: tuple[float, float, float, float],
                                 pts: list[tuple[float, float]], color: str, width: int = 4,
                                 dash: float = 18.0, gap: float = 12.0):
    x1, y1, x2, y2 = [int(round(v)) for v in box]
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    if len(pts) >= 2:
        drawing = True
        rem = dash
        for i in range(len(pts) - 1):
            ax, ay = pts[i]
            bx, by = pts[i + 1]
            seg_len = math.hypot(bx - ax, by - ay)
            if seg_len < 1e-6:
                continue
            dx, dy = (bx - ax) / seg_len, (by - ay) / seg_len
            pos = 0.0
            while pos < seg_len:
                step = min(rem, seg_len - pos)
                nx, ny = ax + dx * (pos + step), ay + dy * (pos + step)
                if drawing:
                    ld.line([(ax + dx * pos, ay + dy * pos), (nx, ny)], fill=color, width=width)
                pos += step
                rem -= step
                if rem <= 1e-6:
                    drawing = not drawing
                    rem = dash if drawing else gap
    crop_box = (x1 + 2, y1 + 2, x2 - 2, y2 - 2)
    cropped = layer.crop(crop_box)
    img.paste(cropped, (x1 + 2, y1 + 2), cropped)


def draw_subplot(img: Image.Image, draw: ImageDraw.ImageDraw,
                 box: tuple[float, float, float, float],
                 xmin: float, xmax: float, ymin: float, ymax: float,
                 xticks: list[float], yticks: list[float],
                 xlabel: str, ylabel: str, subcaption: str,
                 tick_pt: float = 8.6, label_pt: float = 9.2,
                 title_pt: float = 9.4, y_label_center_offset: int = 230):
    mx, my = xdu.draw_axes_2d(
        img, draw, box,
        xmin=xmin, xmax=xmax, ymin=ymin, ymax=ymax,
        xticks=xticks, yticks=yticks,
        xlabel="", ylabel="",
        tick_pt=tick_pt, label_pt=label_pt,
        y_label_offset=310
    )
    ytmp = Image.new("RGBA", (1100, 200), (255, 255, 255, 0))
    yd = ImageDraw.Draw(ytmp)
    xdu.draw_rich(yd, 550, 100, ylabel, pt=label_pt, fill=xdu.PALETTE["black"], anchor="mm")
    yrot = ytmp.rotate(90, expand=True)
    paste_x = int(round(box[0] - y_label_center_offset - yrot.width / 2))
    paste_y = int(round((box[1] + box[3]) / 2 - yrot.height / 2))
    img.paste(yrot, (paste_x, paste_y), yrot)

    xdu.draw_rich(draw, (box[0] + box[2]) / 2, box[3] + 114, xlabel, pt=label_pt)
    xdu.draw_rich(draw, (box[0] + box[2]) / 2, box[3] + 198, subcaption, pt=title_pt)
    return mx, my


def plot_single_distribution(out_path: Path, y_mat: np.ndarray,
                             r_grid: np.ndarray, pdf_th: np.ndarray,
                             f_dense: np.ndarray, psd_th_db: np.ndarray,
                             prf: float, s0_theory: float,
                             amp_ymax: float, amp_yticks: list[float]):
    """按陈闹图3-16经典“上1下2”三子图布局绘制单个相干杂波仿真图（14.0 cm × 9.6 cm @ 300 DPI）。"""
    width_cm = 14.0
    height_cm = 9.6
    img, draw, W, H = xdu.new_canvas(height_cm=height_cm, width_cm=width_cm)

    # 上方全宽子图 (a) 时域幅度包络波形（右边界留足余量，避免 2000 刻度裁切）
    box_a = (355, 58, 3205, 860)
    # 下方左右双子图 (b) 幅度概率密度  (c) 多普勒功率谱
    box_b = (355, 1210, 1555, 1985)
    box_c = (2025, 1210, 3205, 1985)

    # ---------- (a) 时域包络波形 ----------
    n_show = 2000
    env_wave = np.abs(y_mat[0, :n_show])
    mx_a, my_a = draw_subplot(
        img, draw, box_a,
        xmin=0.0, xmax=float(n_show), ymin=0.0, ymax=amp_ymax,
        xticks=[0, 400, 800, 1200, 1600, 2000],
        yticks=amp_yticks,
        xlabel="脉冲序号 [i]n[/i]",
        ylabel="归一化幅度 |[i]x[/i]([i]n[/i])|",
        subcaption="(a) 时域幅度包络波形",
        y_label_center_offset=225
    )
    pts_w = [(mx_a(float(k)), my_a(float(env_wave[k]))) for k in range(n_show)]
    draw_polyline_clipped(img, box_a, pts_w, xdu.PALETTE["blue"], width=2)

    # ---------- (b) 幅度概率密度分布 ----------
    amp_all = np.abs(y_mat).ravel()
    hist_edges = np.linspace(0.0, 3.5, 43)
    counts, _ = np.histogram(amp_all, bins=hist_edges)
    pdf_sim = counts / (len(amp_all) * (hist_edges[1] - hist_edges[0]))

    mx_b, my_b = draw_subplot(
        img, draw, box_b,
        xmin=0.0, xmax=3.5, ymin=0.0, ymax=1.35,
        xticks=[0.0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5],
        yticks=[0.0, 0.4, 0.8, 1.2],
        xlabel="归一化幅度 [i]r[/i]",
        ylabel="概率密度 [i]p[/i]([i]r[/i])",
        subcaption="(b) 幅度概率密度分布",
        y_label_center_offset=225
    )
    bar_layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    bd = ImageDraw.Draw(bar_layer)
    for left, right, val in zip(hist_edges[:-1], hist_edges[1:], pdf_sim):
        bd.rectangle([mx_b(left), my_b(val), mx_b(right), my_b(0.0)],
                     fill=(220, 234, 247, 230), outline=xdu.PALETTE["blue_mid"], width=2)
    crop_b = (int(box_b[0]) + 2, int(box_b[1]) + 2, int(box_b[2]) - 2, int(box_b[3]) - 2)
    img.paste(bar_layer.crop(crop_b), (crop_b[0], crop_b[1]), bar_layer.crop(crop_b))

    pts_pdf = [(mx_b(rv), my_b(pv)) for rv, pv in zip(r_grid, pdf_th)]
    draw_polyline_clipped(img, box_b, pts_pdf, xdu.PALETTE["red"], width=5)

    leg_b = (box_b[2] - 472, box_b[1] + 20, box_b[2] - 20, box_b[1] + 154)
    draw.rectangle(leg_b, fill="#FFFFFF", outline="#9AA8B6", width=2)
    yb1 = leg_b[1] + 40
    draw.rectangle([leg_b[0] + 22, yb1 - 11, leg_b[0] + 76, yb1 + 11],
                   fill="#DCEAF7", outline=xdu.PALETTE["blue_mid"], width=2)
    xdu.draw_rich(draw, leg_b[0] + 94, yb1, "仿真直方图", pt=8.0, anchor="lm")
    yb2 = leg_b[1] + 96
    draw.line([(leg_b[0] + 22, yb2), (leg_b[0] + 76, yb2)], fill=xdu.PALETTE["red"], width=5)
    xdu.draw_rich(draw, leg_b[0] + 94, yb2, "理论曲线", pt=8.0, anchor="lm")

    # ---------- (c) 多普勒功率谱密度 ----------
    freqs, psd_lin, _ = welch_psd_2d(y_mat, fs=prf, nfft=1024, overlap=0.5)
    psd_norm_db = 10.0 * np.log10(np.maximum(psd_lin / s0_theory, 1e-12))

    mx_c, my_c = draw_subplot(
        img, draw, box_c,
        xmin=-120.0, xmax=120.0, ymin=-43.0, ymax=5.0,
        xticks=[-120, -60, 0, 60, 120],
        yticks=[-40, -30, -20, -10, 0],
        xlabel="多普勒频率 [i]f[/i] / Hz",
        ylabel="归一化功率谱 / dB",
        subcaption="(c) 多普勒功率谱密度",
        y_label_center_offset=235
    )
    mask_vis = np.abs(freqs) <= 125.0
    pts_psd_sim = [(mx_c(fv), my_c(pv)) for fv, pv in zip(freqs[mask_vis], psd_norm_db[mask_vis])]
    draw_polyline_clipped(img, box_c, pts_psd_sim, xdu.PALETTE["blue"], width=4)
    pts_psd_th = [(mx_c(fv), my_c(pv)) for fv, pv in zip(f_dense, psd_th_db)]
    draw_dashed_polyline_clipped(img, box_c, pts_psd_th, xdu.PALETTE["red"], width=4, dash=20, gap=12)

    leg_c = (box_c[2] - 472, box_c[1] + 20, box_c[2] - 20, box_c[1] + 154)
    draw.rectangle(leg_c, fill="#FFFFFF", outline="#9AA8B6", width=2)
    yc1 = leg_c[1] + 40
    draw.line([(leg_c[0] + 22, yc1), (leg_c[0] + 76, yc1)], fill=xdu.PALETTE["blue"], width=4)
    xdu.draw_rich(draw, leg_c[0] + 94, yc1, "仿真功率谱", pt=8.0, anchor="lm")
    yc2 = leg_c[1] + 96
    xdu.draw_dashed_line(draw, leg_c[0] + 22, yc2, leg_c[0] + 76, yc2,
                         fill=xdu.PALETTE["red"], width=4, dash=14, gap=8)
    xdu.draw_rich(draw, leg_c[0] + 94, yc2, "理论高斯谱", pt=8.0, anchor="lm")

    for bx in (box_a, box_b, box_c):
        draw.rectangle([bx[0], bx[1], bx[2], bx[3]], outline=xdu.PALETTE["black"], width=4)

    xdu.save_figure(img, out_path, width_cm=width_cm)


def main():
    prf = 1600.0
    f_dc = 0.0
    sigma_f = 20.0
    h = design_gaussian_fir(sigma_f, f_dc, prf, eps_trunc=1e-4)

    n_cells = 128
    n_pulses = 4096

    sigma_r = 1.0 / math.sqrt(2.0)
    sigma_ln = 0.6
    mu_ln = -(sigma_ln ** 2)
    k_w = 1.5
    b_w = 1.0 / math.sqrt(math.gamma(1.0 + 2.0 / k_w))
    nu_k = 1.0
    theta_k = 1.0 / nu_k
    bw_tau = 2.0
    rho_tau = math.exp(-2.0 * math.pi * bw_tau / prf)
    innov_tau = math.sqrt(1.0 - rho_tau * rho_tau)

    rng = np.random.default_rng(2026)

    y_ray = generate_correlated_gaussian(rng, h, n_cells, n_pulses)

    g_ln = generate_correlated_gaussian(rng, h, n_cells, n_pulses)
    p_ln = g_ln.real ** 2 + g_ln.imag ** 2
    r_ln_in = np.sqrt(np.maximum(p_ln, 1e-30))
    u_ln = -np.expm1(-p_ln)
    z_ln = math.sqrt(2.0) * erfinv_vec(2.0 * u_ln - 1.0)
    y_ln = g_ln * (np.exp(mu_ln + sigma_ln * z_ln) / r_ln_in)

    g_weib = generate_correlated_gaussian(rng, h, n_cells, n_pulses)
    p_weib = g_weib.real ** 2 + g_weib.imag ** 2
    y_weib = g_weib * (b_w * (p_weib ** (1.0 / k_w - 0.5)))

    g_k = generate_correlated_gaussian(rng, h, n_cells, n_pulses)
    z_cur = rng.standard_normal(n_cells)
    for _ in range(512):
        z_cur = rho_tau * z_cur + innov_tau * rng.standard_normal(n_cells)
    z_mat = np.empty((n_cells, n_pulses), dtype=np.float64)
    v_mat = rng.standard_normal((n_cells, n_pulses))
    for m in range(n_pulses):
        z_cur = rho_tau * z_cur + innov_tau * v_mat[:, m]
        z_mat[:, m] = z_cur
    erfc_ufunc = np.frompyfunc(math.erfc, 1, 1)
    surv = np.clip(0.5 * erfc_ufunc(z_mat / math.sqrt(2.0)).astype(np.float64), 1e-15, 1.0 - 1e-15)
    y_k = np.sqrt(-np.log(surv) * theta_k) * g_k

    r_grid = np.linspace(1e-3, 3.5, 420)
    pdf_th_ray = (r_grid / (sigma_r ** 2)) * np.exp(-0.5 * (r_grid / sigma_r) ** 2)
    pdf_th_ln = (1.0 / (math.sqrt(2.0 * math.pi) * sigma_ln * r_grid)) * np.exp(
        -((np.log(r_grid) - mu_ln) ** 2) / (2.0 * sigma_ln ** 2)
    )
    pdf_th_weib = (k_w / b_w) * ((r_grid / b_w) ** (k_w - 1.0)) * np.exp(-((r_grid / b_w) ** k_w))
    pdf_th_k = np.array([
        (4.0 / (math.gamma(nu_k) * math.sqrt(theta_k))) *
        ((rv / math.sqrt(theta_k)) ** nu_k) *
        bessel_k_scalar(nu_k - 1.0, 2.0 * rv / math.sqrt(theta_k))
        for rv in r_grid
    ])

    f_dense = np.linspace(-120.0, 120.0, 481)
    psd_th_db = 10.0 * np.log10(np.exp(-((f_dense - f_dc) ** 2) / (2.0 * sigma_f ** 2)) + 1e-20)
    s0_theory = 1.0 / (math.sqrt(2.0 * math.pi) * sigma_f)

    out_dir = Path(__file__).resolve().parent
    plot_single_distribution(out_dir / "fig2_8.png", y_ray, r_grid, pdf_th_ray, f_dense, psd_th_db,
                             prf, s0_theory, amp_ymax=3.5, amp_yticks=[0, 1, 2, 3])
    plot_single_distribution(out_dir / "fig2_10.png", y_ln, r_grid, pdf_th_ln, f_dense, psd_th_db,
                             prf, s0_theory, amp_ymax=5.5, amp_yticks=[0, 1, 2, 3, 4, 5])
    plot_single_distribution(out_dir / "fig2_12.png", y_weib, r_grid, pdf_th_weib, f_dense, psd_th_db,
                             prf, s0_theory, amp_ymax=4.5, amp_yticks=[0, 1, 2, 3, 4])
    plot_single_distribution(out_dir / "fig2_14.png", y_k, r_grid, pdf_th_k, f_dense, psd_th_db,
                             prf, s0_theory, amp_ymax=5.5, amp_yticks=[0, 1, 2, 3, 4, 5])
    print("Generated all 4 individual coherent clutter simulation figures (fig2_8, fig2_10, fig2_12, fig2_14).")


if __name__ == "__main__":
    main()
