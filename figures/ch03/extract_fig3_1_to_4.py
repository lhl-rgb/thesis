"""第三章 3.1 引用插图。按下列 PDF 页码直接渲染原图区域，不重绘。
使用交接说明指定的 Python 环境运行。原论文的图题不入图，书签在 Markdown 中。
尺寸为建议排版宽度，原图的内部字形和字号随原版保留。放大扫描页不增加细节。
"""
import hashlib
from pathlib import Path
import pypdfium2 as pdfium
from PIL.PngImagePlugin import PngInfo

ROOT = Path(r"D:\ZZZ_XDU_LHL\文献\04 GPU并行实现与优化")
OUT = Path(__file__).resolve().parent
PDF = {
    "L032": ("19a0e5276cd2424cd0760b8efd931ada3b86f0c2d471a9c5d934391deea1e9a0",
             "滕琨. 基于GPU+CPU的雷达仿真系统设计与实现. 西安电子科技大学, 2019"),
    "L030": ("4f4d2dd03381cb1daa1f363803a262555eb77fbc580acbef3ca57c7056553416",
             "张鹏飞. 基于CUDA的机载雷达杂波仿真. 西安电子科技大学, 2013"),
}
# 书签后缀、PDF页码、论文页码、原图号、原图边界(左下右上，pt)、建议宽度(cm)
AREAS = [
    ("L030", 49, 43, "4.3", (117, 617, 523, 768), 14.0),
    ("L030", 52, 46, "4.5", (67, 261, 471, 768), 10.5),
    ("L030", 50, 44, "4.4", (129, 303, 412, 771), 9.4),
    ("L032", 70, 54, "3.35", (69, 599, 512, 668), 15.5),
]


def main():
    sources = {}
    for key, (expected, _) in PDF.items():
        file = next(ROOT.rglob(f"{key} *.pdf"))
        if hashlib.sha256(file.read_bytes()).hexdigest() != expected:
            raise ValueError(f"请核对 {key} 的版本和图框边界")
        sources[key] = file
    for idx, (key, page_no, folio, number, area, cm) in enumerate(AREAS, 1):
        with pdfium.PdfDocument(sources[key]) as doc:
            page = doc[page_no-1]
            w, h = page.get_size()
            x0, y0, x1, y1 = area
            bitmap = page.render(scale=cm*300/2.54/(x1-x0), crop=(x0, y0, w-x1, h-y1))
            im = bitmap.to_pil()
            info = PngInfo()
            info.add_itxt("Source", f"{PDF[key][1]}，第{folio}页，图{number}，Lit_{key}")
            info.add_text("Document SHA256", PDF[key][0])
            target = OUT/f"fig3_{idx}.png"
            im.save(target, dpi=(300, 300), pnginfo=info)
            print(target.name, im.size, cm)


if __name__ == "__main__":
    main()
