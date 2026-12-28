"""直接从 NVIDIA 官方 PDF 提取图版，保留原图英文、颜色、尺寸比例。"""
from pathlib import Path
from urllib.request import urlopen
import hashlib
import pypdfium2 as pdfium
from PIL.PngImagePlugin import PngInfo

HERE = Path(__file__).resolve().parent
BASE = "https://docs.nvidia.com/cuda/archive/11.7.0/pdf/"
PG = "CUDA_C_Programming_Guide.pdf"
BP = "CUDA_C_Best_Practices_Guide.pdf"
# PDF 文件名、PDF页、原图号、左下右上边界（pt）、建议插入宽度（cm）、输出文件名
FIGS = [
    (PG, 29, 4, (165, 329, 457, 701), 11.7, "fig3_1_grid.png"),
    (BP, 37, 2, (79, 427, 544, 701), 14.0, "fig3_2_memory_spaces.png"),
    (PG, 31, 5, (130, 201, 492, 701), 14.0, "fig3_2_memory_hierarchy_alt.png"),
]


def extract(sources):
    for file, number, fig, area, width, name in FIGS:
        blob = sources[file]
        with pdfium.PdfDocument(blob) as pdf:
            page = pdf[number-1]
            x, y, u, v = area
            w, h = page.get_size()
            bitmap = page.render(scale=width*300/2.54/(u-x), crop=(x, y, w-u, h-v))
            image = bitmap.to_pil()
            info = PngInfo()
            info.add_text("Source", f"{BASE}{file}#page={number} (NVIDIA, Figure {fig})")
            info.add_text("Document SHA256", hashlib.sha256(blob).hexdigest())
            image.save(HERE/name, dpi=(300, 300), pnginfo=info)
            print(name, image.size)


if __name__ == "__main__":
    extract({file: urlopen(BASE+file, timeout=30).read() for file in (PG, BP)})
