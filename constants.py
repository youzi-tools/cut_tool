from __future__ import annotations

from pathlib import Path


# 项目根目录，用来把 settings.py 里的相对路径转换成绝对路径。
BASE_DIR = Path(__file__).resolve().parent

# 这些格式本身是无损或近似无损存储，auto 模式下可以沿用原格式。
LOSSLESS_FORMATS = {"png", "tiff", "bmp"}

# 程序允许输出的图片格式。auto 会根据输入格式自动决定。
SUPPORTED_FORMATS = {"auto", "png", "jpg", "jpeg", "webp", "tiff", "bmp"}

# 批量扫描目录时，只处理这些扩展名的图片文件。
IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".tif", ".tiff", ".bmp"}

# 常用裁剪尺寸预设，格式为: 预设名称 -> (宽度, 高度)。
DEVICE_PRESETS = {
    "9:16": (1080, 1920),
    "9：16": (1080, 1920),
    "iphone15": (1179, 2556),
    "iphone15-pro": (1179, 2556),
    "iphone15-plus": (1290, 2796),
    "iphone15-pro-max": (1290, 2796),
}
